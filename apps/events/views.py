from datetime import datetime
from urllib.parse import quote

from django.db.models import Case, IntegerField, Prefetch, Q, Value, When
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.views import View

from apps.core.seo import (
    absolute_url,
    build_seo_context,
    image_absolute_url,
    truncate_description,
    website_reference,
)
from apps.destinations.models import Destination
from apps.experiences.models import Experience
from apps.places.models import Place
from apps.routes.models import Route

from .models import Event, EventDay, EventProgramItem


FOOD_CATEGORY_SLUGS = ("restaurantes", "cafeterias", "gastronomia", "comida")
LODGING_CATEGORY_SLUGS = (
    "hoteles",
    "hotel",
    "alojamientos",
    "cabanas",
    "glamping",
    "hostales",
)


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
        today = timezone.localdate()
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
        events = Event.objects.active().filter(destination=destination).select_related("destination")

        if filters["q"]:
            query = filters["q"]
            events = events.filter(
                Q(title__icontains=query)
                | Q(subtitle__icontains=query)
                | Q(short_intro__icontains=query)
                | Q(short_description__icontains=query)
                | Q(description__icontains=query)
                | Q(location_name__icontains=query)
                | Q(organizer_name__icontains=query)
                | Q(category__icontains=query)
            )

        if filters["category"]:
            events = events.filter(category=filters["category"])

        if filters["upcoming"] == "1":
            today = timezone.localdate()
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
        public_items = EventProgramItem.objects.filter(is_active=True).select_related(
            "place",
            "place__category",
        )
        public_days = EventDay.objects.filter(is_active=True).prefetch_related(
            Prefetch("program_items", queryset=public_items, to_attr="public_program_items")
        )
        event = get_object_or_404(
            Event.objects.select_related("destination").prefetch_related(
                Prefetch("program_days", queryset=public_days, to_attr="public_program_days")
            ),
            destination=destination,
            slug=event_slug,
            is_active=True,
        )

        related_events = (
            Event.objects.active()
            .filter(destination=destination)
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
        food_places = _places_for_category(destination, FOOD_CATEGORY_SLUGS, ("restaur", "caf", "gastronom"))[:6]
        lodging_places = _places_for_category(
            destination,
            LODGING_CATEGORY_SLUGS,
            ("hotel", "aloj", "caba", "glamping", "hostal"),
        )[:6]
        excluded_related_slugs = set(FOOD_CATEGORY_SLUGS) | set(LODGING_CATEGORY_SLUGS)
        tourism_places = (
            _base_place_queryset(destination)
            .exclude(category__slug__in=excluded_related_slugs)
            .order_by("-is_featured", "name")[:3]
        )
        routes = Route.objects.filter(destination=destination, is_active=True).order_by(
            "-is_featured", "title"
        )[:3]
        experiences = (
            Experience.objects.filter(destination=destination, is_active=True)
            .select_related("place")
            .order_by("-is_featured", "title")[:3]
        )

        temporal_status = event.get_temporal_status()
        meta_description = truncate_description(
            event.short_intro
            or event.short_description
            or event.description
            or f"Consulta la programación y planea tu visita a {event.title} en {destination.name}."
        )
        canonical_url = absolute_url(request, event.get_absolute_url())
        image_url = _get_event_image_url(request, event, destination)
        schema = _build_event_schema(event, meta_description, canonical_url, image_url)
        share_text = f"{event.title} en {destination.name}: programación e información para tu viaje."
        context = {
            "destination": destination,
            "event": event,
            "program_days": event.public_program_days,
            "related_events": related_events,
            "food_places": food_places,
            "lodging_places": lodging_places,
            "tourism_places": tourism_places,
            "related_routes": routes,
            "related_experiences": experiences,
            "temporal_status": temporal_status,
            "days_until": event.days_until_start(),
            "share_url": canonical_url,
            "share_whatsapp_url": f"https://wa.me/?text={quote(f'{share_text} {canonical_url}', safe='')}",
            "share_facebook_url": f"https://www.facebook.com/sharer/sharer.php?u={quote(canonical_url, safe='')}",
            "share_twitter_url": (
                "https://twitter.com/intent/tweet"
                f"?text={quote(share_text, safe='')}&url={quote(canonical_url, safe='')}"
            ),
        }
        context.update(
            build_seo_context(
                request,
                title=(
                    f"{event.title} {event.start_date.year} en {destination.name} "
                    "— Programación | Ítaca"
                ),
                description=meta_description,
                path=event.get_absolute_url(),
                image_url=image_url,
                seo_type="article",
                schema=schema,
            )
        )
        return render(request, self.template_name, context)


def _base_place_queryset(destination):
    return (
        Place.objects.filter(destination=destination, is_active=True, category__is_active=True)
        .select_related("category", "destination")
        .prefetch_related("services")
    )


def _places_for_category(destination, slugs, name_fragments):
    category_filter = Q(category__slug__in=slugs)
    for fragment in name_fragments:
        category_filter |= Q(category__name__icontains=fragment)
    return _base_place_queryset(destination).filter(category_filter).order_by("-is_featured", "name")


def _get_event_image_url(request, event, destination):
    for image_field in (
        event.hero_image,
        event.cover_image,
        destination.hero_image,
        destination.cover_image,
    ):
        image_url = image_absolute_url(request, image_field)
        if image_url:
            return image_url
    return absolute_url(request, static("images/hero-llanos-villanueva.png"))


def _build_event_schema(event, description, canonical_url, image_url):
    temporal_status = event.get_temporal_status()
    schema = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": event.title,
        "description": description,
        "startDate": _format_schema_datetime(event.start_date, event.start_time),
        "endDate": _format_schema_datetime(event.end_date or event.start_date, event.end_time),
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "eventStatus": (
            "https://schema.org/EventCompleted"
            if temporal_status == "finished"
            else "https://schema.org/EventScheduled"
        ),
        "url": canonical_url,
        "image": image_url,
    }
    if event.location_name or event.address:
        schema["location"] = {
            "@type": "Place",
            "name": event.location_name,
            "address": event.address,
        }
        if event.latitude is not None and event.longitude is not None:
            schema["location"]["geo"] = {
                "@type": "GeoCoordinates",
                "latitude": float(event.latitude),
                "longitude": float(event.longitude),
            }
    if event.organizer_name:
        schema["organizer"] = {
            "@type": "Organization",
            "name": event.organizer_name,
            "url": event.website_url,
        }
    if event.is_free is not None:
        schema["isAccessibleForFree"] = event.is_free
    return schema


def _get_categories_for_destination(destination):
    used_categories = (
        Event.objects.active()
        .filter(destination=destination)
        .order_by()
        .values_list("category", flat=True)
        .distinct()
    )
    labels = dict(Event.Category.choices)
    return [{"value": category, "label": labels.get(category, category)} for category in used_categories]


def _format_schema_datetime(value_date, value_time=None):
    if value_date is None:
        return None
    if value_time is None:
        return value_date.isoformat()
    return datetime.combine(value_date, value_time).isoformat()
