from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404, render
from django.views import View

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
        context = {
            "destination": destination,
            "experience": experience,
            "related_experiences": related_experiences,
            "meta_description": (
                experience.short_description
                or _truncate_meta_description(experience.description)
                or "Consulta esta experiencia turistica en Itaca y descubre actividades locales del destino."
            ),
        }
        return render(request, self.template_name, context)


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


def _truncate_meta_description(value):
    if not value:
        return ""

    clean_value = " ".join(value.split())
    if len(clean_value) <= 155:
        return clean_value

    return f"{clean_value[:152].rstrip()}..."
