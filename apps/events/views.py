from datetime import date, datetime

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

from .models import Event


class EventListView(View):
    template_name = "events/event_list.html"

    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        current_filters = self._get_current_filters(request)
        events = self._get_events(destination, current_filters)
        today = date.today()
        upcoming_events = events.filter(
            Q(end_date__gte=today) | Q(end_date__isnull=True, start_date__gte=today)
        ).order_by("-is_featured", "start_date", "start_time", "title")
        past_events = events.filter(
            Q(end_date__lt=today) | Q(end_date__isnull=True, start_date__lt=today)
        ).order_by("-start_date", "-start_time", "title")

        if current_filters["upcoming"] == "1":
            past_events = Event.objects.none()

        context = {
            "destination": destination,
            "upcoming_events": upcoming_events,
            "past_events": past_events,
            "categories": _get_categories_for_destination(destination),
            "current_filters": current_filters,
            "has_active_filters": any(current_filters.values()),
            "results_count": events.count(),
        }
        title = f"Eventos en {destination.name}, {destination.department} — Ítaca"
        description = (
            f"Consulta eventos, ferias, actividades culturales y planes locales en "
            f"{destination.name}, {destination.department}, dentro de Ítaca."
        )
        canonical_path = reverse(
            "events:event_list",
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
            "category": request.GET.get("category", "").strip(),
            "upcoming": request.GET.get("upcoming", "").strip(),
        }

    def _get_events(self, destination, filters):
        events = Event.objects.filter(destination=destination, is_active=True)

        if filters["q"]:
            query = filters["q"]
            events = events.filter(
                Q(title__icontains=query)
                | Q(short_description__icontains=query)
                | Q(description__icontains=query)
                | Q(location_name__icontains=query)
                | Q(organizer_name__icontains=query)
                | Q(category__icontains=query)
            )

        if filters["category"]:
            events = events.filter(category=filters["category"])

        if filters["upcoming"] == "1":
            today = date.today()
            events = events.filter(
                Q(end_date__gte=today) | Q(end_date__isnull=True, start_date__gte=today)
            )

        return events


class EventDetailView(View):
    template_name = "events/event_detail.html"

    def get(self, request, destination_slug, event_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        event = get_object_or_404(
            Event.objects.select_related("destination"),
            destination=destination,
            slug=event_slug,
            is_active=True,
        )
        related_events = (
            Event.objects.filter(destination=destination, is_active=True)
            .exclude(pk=event.pk)
            .annotate(
                same_category_order=Case(
                    When(category=event.category, then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                )
            )
            .order_by("same_category_order", "-is_featured", "start_date", "title")[:3]
        )
        meta_description = (
            event.short_description
            or truncate_description(event.description)
            or "Consulta información, fecha, lugar y contacto de este evento en Ítaca."
        )
        meta_description = truncate_description(meta_description)
        canonical_url = absolute_url(request, event.get_absolute_url())
        image_url = image_absolute_url(request, event.cover_image)
        schema = {
            "@context": "https://schema.org",
            "@type": "Event",
            "name": event.title,
            "description": meta_description,
            "startDate": _format_schema_datetime(event.start_date, event.start_time),
            "endDate": _format_schema_datetime(
                event.end_date or (event.start_date if event.end_time else None),
                event.end_time,
            ),
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "eventStatus": "https://schema.org/EventScheduled",
            "url": canonical_url,
            "image": image_url,
        }
        if event.location_name or event.address:
            location = {
                "@type": "Place",
                "name": event.location_name,
                "address": event.address,
            }
            if event.latitude is not None and event.longitude is not None:
                location["geo"] = {
                    "@type": "GeoCoordinates",
                    "latitude": float(event.latitude),
                    "longitude": float(event.longitude),
                }
            schema["location"] = location
        if event.organizer_name:
            schema["organizer"] = {
                "@type": "Organization",
                "name": event.organizer_name,
            }
        context = {
            "destination": destination,
            "event": event,
            "related_events": related_events,
        }
        context.update(
            build_seo_context(
                request,
                title=f"{event.title} en {destination.name} — Ítaca",
                description=meta_description,
                path=event.get_absolute_url(),
                image_url=image_url,
                seo_type="article",
                schema=schema,
            )
        )
        return render(request, self.template_name, context)


def _get_categories_for_destination(destination):
    used_categories = (
        Event.objects.filter(destination=destination, is_active=True)
        .order_by()
        .values_list("category", flat=True)
        .distinct()
    )
    labels = dict(Event.Category.choices)
    return [
        {
            "value": category,
            "label": labels.get(category, category),
        }
        for category in used_categories
    ]


def _format_schema_datetime(value_date, value_time=None):
    if value_date is None:
        return None

    if value_time is None:
        return value_date.isoformat()

    return datetime.combine(value_date, value_time).isoformat()

