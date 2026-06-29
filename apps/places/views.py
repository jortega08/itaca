from django.db.models import Avg, Case, IntegerField, Q, Value, When
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import View

from apps.core.seo import (
    absolute_url,
    build_seo_context,
    image_absolute_url,
    truncate_description,
    website_reference,
)
from apps.destinations.models import Destination

from .models import Category, Place, PlaceContactClick, Service


COLOMBIA_MAP_CENTER = {
    "latitude": 4.5709,
    "longitude": -74.2973,
    "zoom": 5,
}


class PlaceListView(View):
    template_name = "places/place_list.html"
    partial_template_name = "places/partials/place_results.html"

    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        current_filters = self._get_current_filters(request)
        places = self._get_places(destination, current_filters)
        categories = (
            Category.objects.filter(
                is_active=True,
                places__destination=destination,
                places__is_active=True,
            )
            .distinct()
            .order_by("name")
        )
        services = (
            Service.objects.filter(
                is_active=True,
                places__destination=destination,
                places__is_active=True,
            )
            .distinct()
            .order_by("name")
        )
        context = {
            "destination": destination,
            "places": places,
            "categories": categories,
            "services": services,
            "current_filters": current_filters,
            "has_active_filters": any(current_filters.values()),
            "results_count": places.count(),
        }
        title = f"Lugares en {destination.name}, {destination.department} — Ítaca"
        description = (
            f"Descubre restaurantes, hoteles, cabañas, piscinas, cafés y lugares "
            f"turísticos en {destination.name}, {destination.department}, dentro de Ítaca."
        )
        canonical_path = reverse(
            "places:place_list",
            kwargs={"destination_slug": destination.slug},
        )
        context.update(
            build_seo_context(
                request,
                title=title,
                description=description,
                path=canonical_path,
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "CollectionPage",
                    "name": title,
                    "description": description,
                    "url": absolute_url(request, canonical_path),
                    "isPartOf": website_reference(request),
                    "about": {
                        "@type": "TouristDestination",
                        "name": destination.name,
                    },
                },
            )
        )

        if request.headers.get("HX-Request"):
            return render(request, self.partial_template_name, context)

        return render(request, self.template_name, context)

    def _get_current_filters(self, request):
        return {
            "q": request.GET.get("q", "").strip(),
            "category": request.GET.get("category", "").strip(),
            "service": request.GET.get("service", "").strip(),
            "featured": request.GET.get("featured", "").strip(),
            "verified": request.GET.get("verified", "").strip(),
        }

    def _get_places(self, destination, filters):
        places = (
            Place.objects.filter(destination=destination, is_active=True)
            .select_related("destination", "category")
            .prefetch_related("services")
            .order_by("-is_featured", "-is_verified", "name")
        )

        if filters["q"]:
            query = filters["q"]
            places = places.filter(
                Q(name__icontains=query)
                | Q(short_description__icontains=query)
                | Q(description__icontains=query)
                | Q(address__icontains=query)
                | Q(neighborhood_or_sector__icontains=query)
                | Q(category__name__icontains=query)
                | Q(services__name__icontains=query)
            )

        if filters["category"]:
            places = places.filter(
                category__slug=filters["category"],
                category__is_active=True,
            )

        if filters["service"]:
            places = places.filter(
                services__slug=filters["service"],
                services__is_active=True,
            )

        if filters["featured"] == "1":
            places = places.filter(is_featured=True)

        if filters["verified"] == "1":
            places = places.filter(is_verified=True)

        return places.distinct()


class PlaceDetailView(View):
    template_name = "places/place_detail.html"

    def get(self, request, destination_slug, place_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        place = get_object_or_404(
            Place.objects.select_related("destination", "category").prefetch_related(
                "services",
                "images",
            ),
            destination=destination,
            slug=place_slug,
            is_active=True,
        )
        gallery_images = place.images.filter(is_active=True).order_by(
            "order",
            "created_at",
        )
        related_places = (
            Place.objects.filter(destination=destination, is_active=True)
            .exclude(pk=place.pk)
            .select_related("destination", "category")
            .prefetch_related("services")
            .annotate(
                same_category_order=Case(
                    When(category_id=place.category_id, then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                )
            )
            .order_by("same_category_order", "-is_featured", "-is_verified", "name")[:3]
        )
        meta_description = (
            place.short_description
            or truncate_description(place.description)
            or "Consulta información, ubicación, servicios y contacto de este lugar en Ítaca."
        )
        meta_description = truncate_description(meta_description)
        canonical_url = absolute_url(request, place.get_absolute_url())
        image_url = image_absolute_url(request, place.cover_image)
        schema = {
            "@context": "https://schema.org",
            "@type": "LocalBusiness",
            "name": place.name,
            "description": meta_description,
            "url": canonical_url,
            "telephone": place.phone,
            "image": image_url,
            "address": {
                "@type": "PostalAddress",
                "streetAddress": place.address,
                "addressLocality": destination.name,
                "addressRegion": destination.department,
                "addressCountry": "CO",
            },
        }
        if place.latitude is not None and place.longitude is not None:
            schema["geo"] = {
                "@type": "GeoCoordinates",
                "latitude": float(place.latitude),
                "longitude": float(place.longitude),
            }
        context = {
            "destination": destination,
            "place": place,
            "gallery_images": gallery_images,
            "related_places": related_places,
            "contact_actions": _build_contact_actions(place),
        }
        context.update(
            build_seo_context(
                request,
                title=f"{place.name} en {destination.name}, {destination.department} — Ítaca",
                description=meta_description,
                path=place.get_absolute_url(),
                image_url=image_url,
                seo_type="article",
                schema=schema,
            )
        )
        return render(request, self.template_name, context)


class PlaceContactRedirectView(View):
    valid_click_types = {
        PlaceContactClick.ClickType.WHATSAPP,
        PlaceContactClick.ClickType.PHONE,
        PlaceContactClick.ClickType.MAP,
        PlaceContactClick.ClickType.WEBSITE,
        PlaceContactClick.ClickType.INSTAGRAM,
        PlaceContactClick.ClickType.FACEBOOK,
    }

    def get(self, request, destination_slug, place_slug, click_type):
        if click_type not in self.valid_click_types:
            raise Http404("Tipo de contacto no válido.")

        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        place = get_object_or_404(
            Place,
            destination=destination,
            slug=place_slug,
            is_active=True,
        )
        target_url = _get_contact_target_url(place, click_type)

        if not target_url:
            raise Http404("Este lugar no tiene disponible ese dato de contacto.")

        PlaceContactClick.objects.create(
            place=place,
            destination=destination,
            click_type=click_type,
            ip_address=_get_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )
        return HttpResponseRedirect(target_url)


class PlaceMapView(View):
    template_name = "places/place_map.html"

    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        categories = (
            Category.objects.filter(
                is_active=True,
                places__destination=destination,
                places__is_active=True,
                places__latitude__isnull=False,
                places__longitude__isnull=False,
            )
            .distinct()
            .order_by("name")
        )
        places_with_coordinates_count = Place.objects.filter(
            destination=destination,
            is_active=True,
            latitude__isnull=False,
            longitude__isnull=False,
        ).count()
        context = {
            "destination": destination,
            "categories": categories,
            "map_center": _get_map_center(destination),
            "map_points_url": reverse(
                "places:place_map_points",
                kwargs={"destination_slug": destination.slug},
            ),
            "places_with_coordinates_count": places_with_coordinates_count,
        }
        title = f"Mapa turístico de {destination.name}, {destination.department} — Ítaca"
        description = (
            f"Consulta en el mapa lugares, restaurantes, alojamientos, piscinas y "
            f"puntos de interés de {destination.name}, {destination.department}, dentro de Ítaca."
        )
        canonical_path = reverse(
            "places:place_map",
            kwargs={"destination_slug": destination.slug},
        )
        context.update(
            build_seo_context(
                request,
                title=title,
                description=description,
                path=canonical_path,
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "CollectionPage",
                    "name": title,
                    "description": description,
                    "url": absolute_url(request, canonical_path),
                    "isPartOf": website_reference(request),
                    "about": {
                        "@type": "TouristDestination",
                        "name": destination.name,
                    },
                },
            )
        )
        return render(request, self.template_name, context)


class PlaceMapPointsView(View):
    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        places = (
            Place.objects.filter(
                destination=destination,
                is_active=True,
                latitude__isnull=False,
                longitude__isnull=False,
            )
            .select_related("destination", "category")
            .order_by("-is_featured", "-is_verified", "name")
        )
        points = [_serialize_map_point(place) for place in places]
        return JsonResponse(points, safe=False)


def _build_contact_actions(place):
    actions = [
        {
            "type": PlaceContactClick.ClickType.WHATSAPP,
            "label": "WhatsApp",
            "is_available": bool(place.get_whatsapp_url()),
        },
        {
            "type": PlaceContactClick.ClickType.PHONE,
            "label": "Llamar",
            "is_available": bool(place.phone),
        },
        {
            "type": PlaceContactClick.ClickType.MAP,
            "label": "Cómo llegar",
            "is_available": bool(place.get_google_maps_url()),
        },
        {
            "type": PlaceContactClick.ClickType.WEBSITE,
            "label": "Sitio web",
            "is_available": bool(place.website_url),
        },
        {
            "type": PlaceContactClick.ClickType.INSTAGRAM,
            "label": "Instagram",
            "is_available": bool(place.instagram_url),
        },
        {
            "type": PlaceContactClick.ClickType.FACEBOOK,
            "label": "Facebook",
            "is_available": bool(place.facebook_url),
        },
    ]
    return [action for action in actions if action["is_available"]]


def _get_contact_target_url(place, click_type):
    targets = {
        PlaceContactClick.ClickType.WHATSAPP: place.get_whatsapp_url(),
        PlaceContactClick.ClickType.PHONE: f"tel:{place.phone}" if place.phone else "",
        PlaceContactClick.ClickType.MAP: place.get_google_maps_url(),
        PlaceContactClick.ClickType.WEBSITE: place.website_url,
        PlaceContactClick.ClickType.INSTAGRAM: place.instagram_url,
        PlaceContactClick.ClickType.FACEBOOK: place.facebook_url,
    }
    return targets.get(click_type, "")


def _get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded_for:
        return forwarded_for.split(",", 1)[0].strip()

    return request.META.get("REMOTE_ADDR")


def _get_map_center(destination):
    if destination.latitude is not None and destination.longitude is not None:
        return {
            "latitude": float(destination.latitude),
            "longitude": float(destination.longitude),
            "zoom": 13,
        }

    averages = Place.objects.filter(
        destination=destination,
        is_active=True,
        latitude__isnull=False,
        longitude__isnull=False,
    ).aggregate(latitude=Avg("latitude"), longitude=Avg("longitude"))

    if averages["latitude"] is not None and averages["longitude"] is not None:
        return {
            "latitude": float(averages["latitude"]),
            "longitude": float(averages["longitude"]),
            "zoom": 13,
        }

    return COLOMBIA_MAP_CENTER.copy()


def _serialize_map_point(place):
    return {
        "id": place.id,
        "name": place.name,
        "slug": place.slug,
        "category": place.category.name,
        "category_slug": place.category.slug,
        "short_description": place.short_description,
        "address": place.address,
        "sector": place.neighborhood_or_sector,
        "latitude": float(place.latitude),
        "longitude": float(place.longitude),
        "detail_url": place.get_absolute_url(),
        "map_url": reverse(
            "places:place_contact_redirect",
            kwargs={
                "destination_slug": place.destination.slug,
                "place_slug": place.slug,
                "click_type": PlaceContactClick.ClickType.MAP,
            },
        ),
        "whatsapp_url": (
            reverse(
                "places:place_contact_redirect",
                kwargs={
                    "destination_slug": place.destination.slug,
                    "place_slug": place.slug,
                    "click_type": PlaceContactClick.ClickType.WHATSAPP,
                },
            )
            if place.get_whatsapp_url()
            else None
        ),
        "is_featured": place.is_featured,
        "is_verified": place.is_verified,
    }

