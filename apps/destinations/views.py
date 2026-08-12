from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from django.views.generic import DetailView, ListView

from apps.core.seo import (
    absolute_url,
    build_seo_context,
    image_absolute_url,
    truncate_description,
    website_reference,
)
from apps.events.models import Event
from apps.experiences.models import Experience
from apps.places.models import Place
from apps.routes.models import Route

from .models import Destination


class DestinationListView(ListView):
    model = Destination
    template_name = "destinations/destination_list.html"
    context_object_name = "destinations"

    def get_queryset(self):
        queryset = Destination.objects.filter(is_active=True)
        self.query = self.request.GET.get("q", "").strip()[:120]
        self.region = self.request.GET.get("region", "").strip()
        self.department = self.request.GET.get("department", "").strip()[:120]

        valid_regions = {value for value, _label in Destination.Region.choices}
        if self.region not in valid_regions:
            self.region = ""
        if self.query:
            queryset = queryset.filter(
                Q(name__icontains=self.query)
                | Q(department__icontains=self.query)
                | Q(short_description__icontains=self.query)
                | Q(tourism_slogan__icontains=self.query)
            )
        if self.region:
            queryset = queryset.filter(region=self.region)
        if self.department:
            queryset = queryset.filter(department__iexact=self.department)
        return queryset.order_by("-is_featured", "name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_destinations_count"] = len(context["destinations"])
        context["destination_filters"] = {
            "q": self.query,
            "region": self.region,
            "department": self.department,
        }
        context["region_choices"] = Destination.Region.choices
        context["department_choices"] = list(
            Destination.objects.filter(is_active=True)
            .exclude(department="")
            .order_by("department")
            .values_list("department", flat=True)
            .distinct()
        )
        title = "Destinos en Ítaca — Explora Colombia"
        description = (
            "Explora destinos colombianos en Ítaca y descubre ciudades, municipios, "
            "cultura, naturaleza, alojamientos, restaurantes y experiencias locales."
        )
        canonical_path = reverse("destinations:destination_list")
        canonical_url = absolute_url(self.request, canonical_path)
        context.update(
            build_seo_context(
                self.request,
                title=title,
                description=description,
                path=canonical_path,
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "CollectionPage",
                    "name": title,
                    "description": description,
                    "url": canonical_url,
                    "isPartOf": website_reference(self.request),
                },
            )
        )
        return context


class DestinationDetailView(DetailView):
    model = Destination
    template_name = "destinations/destination_detail.html"
    context_object_name = "destination"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Destination.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        destination = self.object
        meta_description = (
            destination.short_description
            or destination.tourism_slogan
            or (
                "Explora este destino colombiano en Ítaca: cultura, naturaleza, "
                "alojamientos, restaurantes, eventos y experiencias locales."
            )
        )
        meta_description = truncate_description(meta_description)
        canonical_url = absolute_url(self.request, destination.get_absolute_url())
        image_url = image_absolute_url(
            self.request,
            destination.hero_image or destination.cover_image,
        )
        schema = {
            "@context": "https://schema.org",
            "@type": "TouristDestination",
            "name": destination.name,
            "description": meta_description,
            "url": canonical_url,
            "image": image_url,
            "address": {
                "@type": "PostalAddress",
                "addressLocality": destination.name,
                "addressRegion": destination.department,
                "addressCountry": "CO",
            },
        }
        if destination.latitude is not None and destination.longitude is not None:
            schema["geo"] = {
                "@type": "GeoCoordinates",
                "latitude": float(destination.latitude),
                "longitude": float(destination.longitude),
            }
        context.update(
            build_seo_context(
                self.request,
                title=f"{destination.name}, {destination.department} — Ítaca",
                description=meta_description,
                path=destination.get_absolute_url(),
                image_url=image_url,
                seo_type="article",
                schema=schema,
            )
        )
        context["future_sections"] = [
            {
                "title": "Lugares",
                "description": (
                    "Restaurantes, hoteles, cabañas, piscinas, cafés y sitios "
                    "turísticos del destino."
                ),
                "url": reverse(
                    "places:place_list",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
            {
                "title": "Mapa",
                "description": (
                    "Ubica visualmente los puntos de interés y planea mejor tu recorrido."
                ),
                "url": reverse(
                    "places:place_map",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
            {
                "title": "Eventos",
                "description": (
                    "Conoce ferias, festivales, encuentros culturales y actividades locales."
                ),
                "url": reverse(
                    "events:event_list",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
            {
                "title": "Rutas",
                "description": (
                    "Explora recorridos sugeridos para vivir el destino de forma organizada."
                ),
                "url": reverse(
                    "routes:route_list",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
            {
                "title": "Experiencias",
                "description": (
                    "Descubre actividades locales, naturaleza, gastronomía y cultura."
                ),
                "url": reverse(
                    "experiences:experience_list",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
        ]
        context["featured_places"] = (
            Place.objects.filter(destination=destination, is_active=True)
            .select_related("category")
            .order_by("-is_featured", "name")[:3]
        )
        today = timezone.localdate()
        context["upcoming_events"] = (
            Event.objects.filter(destination=destination, is_active=True)
            .filter(Q(end_date__gte=today) | Q(end_date__isnull=True, start_date__gte=today))
            .order_by("start_date", "start_time", "-is_featured", "title")[:3]
        )
        context["featured_routes"] = Route.objects.filter(
            destination=destination,
            is_active=True,
            is_featured=True,
        ).order_by("title")[:3]
        context["featured_experiences"] = Experience.objects.filter(
            destination=destination,
            is_active=True,
            is_featured=True,
        ).select_related("place", "place__category").order_by("title")[:3]
        return context
