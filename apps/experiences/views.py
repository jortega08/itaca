from django.db.models import Case, IntegerField, Q, Value, When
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

from .models import Experience


class ExperienceListView(View):
    template_name = "experiences/experience_list.html"

    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        current_filters = self._get_current_filters(request)
        experiences = self._get_experiences(destination, current_filters)
        context = {
            "destination": destination,
            "experiences": experiences,
            "experience_types": _get_experience_types_for_destination(destination),
            "current_filters": current_filters,
            "has_active_filters": any(current_filters.values()),
            "results_count": experiences.count(),
        }
        title = f"Experiencias en {destination.name}, {destination.department} — Ítaca"
        description = (
            f"Descubre experiencias turísticas, actividades locales, naturaleza, "
            f"gastronomía y cultura en {destination.name}, {destination.department}, "
            f"dentro de Ítaca."
        )
        canonical_path = reverse(
            "experiences:experience_list",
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

    def _get_current_filters(self, request):
        return {
            "q": request.GET.get("q", "").strip(),
            "type": request.GET.get("type", "").strip(),
            "featured": request.GET.get("featured", "").strip(),
        }

    def _get_experiences(self, destination, filters):
        experiences = (
            Experience.objects.filter(destination=destination, is_active=True)
            .select_related("place", "place__category")
            .order_by("-is_featured", "title")
        )

        if filters["q"]:
            query = filters["q"]
            experiences = experiences.filter(
                Q(title__icontains=query)
                | Q(short_description__icontains=query)
                | Q(description__icontains=query)
                | Q(recommended_for__icontains=query)
                | Q(experience_type__icontains=query)
                | Q(meeting_point__icontains=query)
                | Q(contact_name__icontains=query)
            )

        if filters["type"]:
            experiences = experiences.filter(experience_type=filters["type"])

        if filters["featured"] == "1":
            experiences = experiences.filter(is_featured=True)

        return experiences


class ExperienceDetailView(View):
    template_name = "experiences/experience_detail.html"

    def get(self, request, destination_slug, experience_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        experience = get_object_or_404(
            Experience.objects.select_related(
                "destination",
                "place",
                "place__category",
            ),
            destination=destination,
            slug=experience_slug,
            is_active=True,
        )
        related_experiences = (
            Experience.objects.filter(destination=destination, is_active=True)
            .select_related("place", "place__category")
            .exclude(pk=experience.pk)
            .annotate(
                same_type_order=Case(
                    When(experience_type=experience.experience_type, then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                )
            )
            .order_by("same_type_order", "-is_featured", "title")[:3]
        )
        meta_description = (
            experience.short_description
            or truncate_description(experience.description)
            or "Consulta esta experiencia turística en Ítaca y descubre actividades locales del destino."
        )
        meta_description = truncate_description(meta_description)
        canonical_url = absolute_url(request, experience.get_absolute_url())
        image_url = image_absolute_url(request, experience.cover_image)
        schema = _build_experience_schema(
            experience=experience,
            destination=destination,
            canonical_url=canonical_url,
            description=meta_description,
            image_url=image_url,
        )
        context = {
            "destination": destination,
            "experience": experience,
            "related_experiences": related_experiences,
        }
        context.update(
            build_seo_context(
                request,
                title=f"{experience.title} en {destination.name} — Ítaca",
                description=meta_description,
                path=experience.get_absolute_url(),
                image_url=image_url,
                seo_type="article",
                schema=schema,
            )
        )
        return render(request, self.template_name, context)


def _build_experience_schema(*, experience, destination, canonical_url, description, image_url):
    latitude, longitude = _get_experience_coordinates(experience)
    has_location_signal = bool(
        experience.place_id or experience.meeting_point or latitude is not None
    )

    if not has_location_signal:
        return {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": experience.title,
            "description": description,
            "url": canonical_url,
            "image": image_url,
            "about": destination.name,
        }

    schema = {
        "@context": "https://schema.org",
        "@type": "TouristAttraction",
        "name": experience.title,
        "description": description,
        "url": canonical_url,
        "image": image_url,
        "isPartOf": {
            "@type": "TouristDestination",
            "name": destination.name,
        },
    }
    address = experience.meeting_point or getattr(experience.place, "address", "")
    if address:
        schema["address"] = {
            "@type": "PostalAddress",
            "streetAddress": address,
            "addressLocality": destination.name,
            "addressRegion": destination.department,
            "addressCountry": "CO",
        }
    if latitude is not None and longitude is not None:
        schema["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": float(latitude),
            "longitude": float(longitude),
        }

    return schema


def _get_experience_coordinates(experience):
    if experience.latitude is not None and experience.longitude is not None:
        return experience.latitude, experience.longitude

    if (
        experience.place
        and experience.place.latitude is not None
        and experience.place.longitude is not None
    ):
        return experience.place.latitude, experience.place.longitude

    return None, None


def _get_experience_types_for_destination(destination):
    used_types = (
        Experience.objects.filter(destination=destination, is_active=True)
        .order_by()
        .values_list("experience_type", flat=True)
        .distinct()
    )
    labels = dict(Experience.ExperienceType.choices)
    return [
        {
            "value": experience_type,
            "label": labels.get(experience_type, experience_type),
        }
        for experience_type in used_types
    ]

