import json
from io import BytesIO
from urllib.parse import quote

import qrcode
from PIL import Image
from django.db.models import Avg, Case, IntegerField, Q, Value, When
from django.http import Http404, HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from apps.core.seo import (
    absolute_url,
    build_seo_context,
    image_absolute_url,
    truncate_description,
    website_reference,
)
from apps.destinations.models import Destination

from .analytics import track_landing_event
from .models import (
    Category,
    Place,
    PlaceContactClick,
    PlaceExternalReviewSource,
    PlaceLandingEvent,
    Service,
)


COLOMBIA_MAP_CENTER = {
    "latitude": 4.5709,
    "longitude": -74.2973,
    "zoom": 5,
}

MAIN_CTA_LABELS = {
    Place.MainCtaType.WHATSAPP: "WhatsApp",
    Place.MainCtaType.PHONE: "Llamar",
    Place.MainCtaType.MAP: "Como llegar",
    Place.MainCtaType.WEBSITE: "Sitio web",
    Place.MainCtaType.INSTAGRAM: "Instagram",
    Place.MainCtaType.FACEBOOK: "Facebook",
    Place.MainCtaType.MENU: "Ver menu",
}

TRACKED_CTA_TYPES = {
    Place.MainCtaType.WHATSAPP: PlaceContactClick.ClickType.WHATSAPP,
    Place.MainCtaType.PHONE: PlaceContactClick.ClickType.PHONE,
    Place.MainCtaType.MAP: PlaceContactClick.ClickType.MAP,
    Place.MainCtaType.WEBSITE: PlaceContactClick.ClickType.WEBSITE,
    Place.MainCtaType.INSTAGRAM: PlaceContactClick.ClickType.INSTAGRAM,
    Place.MainCtaType.FACEBOOK: PlaceContactClick.ClickType.FACEBOOK,
}

MAIN_CTA_FALLBACKS = (
    Place.MainCtaType.WHATSAPP,
    Place.MainCtaType.MAP,
    Place.MainCtaType.PHONE,
    Place.MainCtaType.WEBSITE,
    Place.MainCtaType.INSTAGRAM,
    Place.MainCtaType.MENU,
)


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
                "highlights",
                "external_review_sources",
            ),
            destination=destination,
            slug=place_slug,
            is_active=True,
        )
        track_landing_event(request, place, PlaceLandingEvent.EventType.LANDING_VIEW)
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
        landing_headline = place.landing_headline or place.name
        landing_subheadline = place.landing_subheadline or place.short_description
        landing_intro = place.landing_intro or place.description or place.short_description
        landing_highlights = place.highlights.filter(is_active=True).order_by(
            "order",
            "created_at",
        )
        external_review_sources = PlaceExternalReviewSource.objects.filter(
            place=place,
            is_active=True,
        ).order_by("order", "platform")
        share_context = _build_place_share_context(request, place)
        meta_description = (
            landing_subheadline
            or landing_intro
            or "Consulta información, ubicación, servicios y contacto de este lugar en Ítaca."
        )
        meta_description = truncate_description(meta_description)
        canonical_url = absolute_url(request, place.get_absolute_url())
        image_url = image_absolute_url(
            request,
            place.hero_image
            or place.cover_image
            or destination.hero_image
            or destination.cover_image,
        )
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
            "landing_gallery_images": _build_landing_gallery_images(
                place,
                gallery_images,
            ),
            "landing_headline": landing_headline,
            "landing_subheadline": landing_subheadline,
            "landing_intro": landing_intro,
            "landing_highlights": landing_highlights,
            "external_review_sources": external_review_sources,
            "main_cta": _build_main_cta(place),
            "related_places": related_places,
            "contact_actions": _build_contact_actions(place),
        }
        context.update(share_context)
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


class PlaceQRCodeView(View):
    def get(self, request, destination_slug, place_slug):
        _, place = _get_active_destination_and_place(destination_slug, place_slug)
        track_landing_event(request, place, PlaceLandingEvent.EventType.QR_VIEW)
        share_url = absolute_url(request, place.get_absolute_url())
        image = _generate_place_qr_image(share_url)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return HttpResponse(buffer.getvalue(), content_type="image/png")


class PlacePromotionKitView(View):
    template_name = "places/place_promotion_kit.html"

    def get(self, request, destination_slug, place_slug):
        destination, place = _get_active_destination_and_place(
            destination_slug,
            place_slug,
        )
        track_landing_event(
            request,
            place,
            PlaceLandingEvent.EventType.PROMOTION_KIT_VIEW,
        )
        landing_headline = place.landing_headline or place.name
        share_context = _build_place_share_context(request, place)
        context = {
            "destination": destination,
            "place": place,
            "landing_headline": landing_headline,
            "promotion_texts": _build_promotion_texts(place, share_context["share_url"]),
        }
        context.update(share_context)
        context.update(
            build_seo_context(
                request,
                title=f"Kit de promoción de {place.name} — Ítaca",
                description=(
                    f"Textos sugeridos, enlace público y QR para compartir la landing "
                    f"de {place.name} en Ítaca."
                ),
                path=reverse(
                    "places:place_promotion_kit",
                    kwargs={
                        "destination_slug": destination.slug,
                        "place_slug": place.slug,
                    },
                ),
                seo_type="website",
            )
        )
        context["seo_robots"] = "noindex,follow"
        return render(request, self.template_name, context)


@method_decorator(csrf_exempt, name="dispatch")
class PlacePromotionEventView(View):
    allowed_event_types = {
        PlaceLandingEvent.EventType.COPY_LINK,
        PlaceLandingEvent.EventType.SHARE_WHATSAPP,
        PlaceLandingEvent.EventType.SHARE_FACEBOOK,
        PlaceLandingEvent.EventType.SHARE_TWITTER,
    }

    def post(self, request, destination_slug, place_slug):
        _, place = _get_active_destination_and_place(destination_slug, place_slug)
        event_type = _get_request_event_type(request)

        if event_type not in self.allowed_event_types:
            return JsonResponse(
                {"ok": False, "error": "Invalid event_type"},
                status=400,
            )

        track_landing_event(request, place, event_type)
        return JsonResponse({"ok": True})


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
            "type": PlaceContactClick.ClickType.MAP,
            "label": "Cómo llegar",
            "is_available": bool(place.get_google_maps_url()),
        },
        {
            "type": PlaceContactClick.ClickType.PHONE,
            "label": "Llamar",
            "is_available": bool(place.phone),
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
    available_actions = []
    for action in actions:
        if not action["is_available"]:
            continue

        action["url"] = _build_tracked_contact_url(place, action["type"])
        available_actions.append(action)

    return available_actions


def _build_main_cta(place):
    requested_type = place.main_cta_type
    if not requested_type and place.get_whatsapp_url():
        requested_type = Place.MainCtaType.WHATSAPP

    candidate_types = []
    if requested_type:
        candidate_types.append(requested_type)

    for fallback_type in MAIN_CTA_FALLBACKS:
        if fallback_type not in candidate_types:
            candidate_types.append(fallback_type)

    for cta_type in candidate_types:
        cta = _build_cta_for_type(place, cta_type, requested_type)
        if cta:
            return cta

    return None


def _build_cta_for_type(place, cta_type, requested_type):
    if cta_type == Place.MainCtaType.MENU:
        if not place.menu_url:
            return None

        return {
            "label": _resolve_cta_label(place, cta_type, requested_type),
            "url": place.menu_url,
            "type": cta_type,
            "is_external": True,
        }

    click_type = TRACKED_CTA_TYPES.get(cta_type)
    if not click_type or not _get_contact_target_url(place, click_type):
        return None

    return {
        "label": _resolve_cta_label(place, cta_type, requested_type),
        "url": _build_tracked_contact_url(place, click_type),
        "type": cta_type,
        "is_external": False,
    }


def _resolve_cta_label(place, cta_type, requested_type):
    if cta_type == requested_type and place.main_cta_label:
        return place.main_cta_label

    return MAIN_CTA_LABELS.get(cta_type, "Contactar")


def _build_tracked_contact_url(place, click_type):
    return reverse(
        "places:place_contact_redirect",
        kwargs={
            "destination_slug": place.destination.slug,
            "place_slug": place.slug,
            "click_type": click_type,
        },
    )


def _build_place_share_context(request, place):
    share_url = absolute_url(request, place.get_absolute_url())
    share_text = _build_share_text(place, share_url)
    promotion_kit_path = reverse(
        "places:place_promotion_kit",
        kwargs={
            "destination_slug": place.destination.slug,
            "place_slug": place.slug,
        },
    )
    qr_path = reverse(
        "places:place_qr",
        kwargs={
            "destination_slug": place.destination.slug,
            "place_slug": place.slug,
        },
    )
    promotion_event_path = reverse(
        "places:place_promotion_event",
        kwargs={
            "destination_slug": place.destination.slug,
            "place_slug": place.slug,
        },
    )

    return {
        "share_url": share_url,
        "share_text": share_text,
        "share_whatsapp_url": f"https://wa.me/?text={quote(share_text, safe='')}",
        "share_facebook_url": (
            "https://www.facebook.com/sharer/sharer.php"
            f"?u={quote(share_url, safe='')}"
        ),
        "share_twitter_url": (
            "https://twitter.com/intent/tweet"
            f"?text={quote(share_text, safe='')}&url={quote(share_url, safe='')}"
        ),
        "promotion_kit_url": absolute_url(request, promotion_kit_path),
        "promotion_event_url": absolute_url(request, promotion_event_path),
        "qr_url": absolute_url(request, qr_path),
    }


def _build_share_text(place, share_url):
    share_intro = place.landing_headline or place.short_description
    if share_intro:
        return f"Conoce {place.name} en Ítaca — {share_intro}. {share_url}"

    return f"Conoce {place.name} en Ítaca. {share_url}"


def _build_promotion_texts(place, share_url):
    headline_sentence = f" {place.landing_headline}." if place.landing_headline else ""
    return {
        "whatsapp": (
            f"Conoce nuestro perfil en Ítaca: {place.name}.{headline_sentence} "
            f"Encuentra ubicación, contacto, fotos y más información aquí: {share_url}"
        ),
        "social": (
            f"Estamos en Ítaca.{headline_sentence} Descubre nuestra información, "
            f"ubicación, contacto y reputación en un solo lugar: {share_url}"
        ),
        "bio": f"Nuestro perfil en Ítaca: {share_url}",
        "story": (
            f"Visítanos y conoce más sobre {place.name} en Ítaca.{headline_sentence} "
            f"Aquí encuentras cómo llegar, contacto, servicios y más información.\n"
            f"{share_url}"
        ),
    }


def _generate_place_qr_image(value):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=12,
        border=4,
    )
    qr.add_data(value)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#0D2340", back_color="white").convert("RGB")
    return image.resize((512, 512), Image.Resampling.NEAREST)


def _get_request_event_type(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return ""

    return str(payload.get("event_type", "")).strip()


def _get_active_destination_and_place(destination_slug, place_slug):
    destination = get_object_or_404(
        Destination,
        slug=destination_slug,
        is_active=True,
    )
    place = get_object_or_404(
        Place.objects.select_related("destination", "category"),
        destination=destination,
        slug=place_slug,
        is_active=True,
    )
    return destination, place


def _build_landing_gallery_images(place, gallery_images):
    images = []
    seen_names = set()

    def add_image(image_field, alt_text):
        if not image_field:
            return

        image_name = getattr(image_field, "name", "")
        if not image_name or image_name in seen_names:
            return

        try:
            image_url = image_field.url
        except ValueError:
            return

        seen_names.add(image_name)
        images.append(
            {
                "url": image_url,
                "alt": alt_text,
            }
        )

    add_image(place.hero_image, f"Imagen principal de {place.name} en {place.destination.name}")
    add_image(place.cover_image, f"Imagen de {place.name} en {place.destination.name}")

    for image in gallery_images:
        add_image(
            image.image,
            image.alt_text or f"Imagen de {place.name} en {place.destination.name}",
        )

    return images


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
