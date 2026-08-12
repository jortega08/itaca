import json
from datetime import datetime, timedelta
from urllib.parse import quote

from django.db.models import Case, IntegerField, Prefetch, Q, Value, When
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date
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

from .models import Event, EventDay, EventProgramItem, EventProgramPoint, EventSource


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
        public_sources = EventSource.objects.order_by(
            "-is_primary", "-is_official", "publisher", "title"
        )
        event = get_object_or_404(
            Event.objects.select_related("destination").prefetch_related(
                Prefetch("program_days", queryset=public_days, to_attr="public_program_days"),
                Prefetch("sources", queryset=public_sources, to_attr="public_sources"),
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
        program_context = _build_program_context(
            event,
            selected_date=request.GET.get("dia", ""),
        )
        context = {
            "destination": destination,
            "event": event,
            "program_days": event.public_program_days,
            "event_sources": event.public_sources,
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
        context.update(program_context)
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


class EventProgramItemDetailView(View):
    template_name = "events/program_item_detail.html"

    def get(self, request, destination_slug, event_slug, activity_slug):
        item = _get_public_program_item(destination_slug, event_slug, activity_slug)
        event = item.event_day.event
        destination = event.destination
        meta_description = truncate_description(
            item.description
            or item.route_summary
            or f"Información de {item.title}, actividad de {event.title} en {destination.name}."
        )
        canonical_path = item.get_absolute_url()
        canonical_url = absolute_url(request, canonical_path)
        image_url = _get_event_image_url(request, event, destination)
        title = f"{item.title} — {event.title} en {destination.name} | Ítaca"
        context = {
            "destination": destination,
            "event": event,
            "program_item": item,
            "route_points": item.public_route_points,
            "program_item_status": _get_program_item_status(item),
            "route_geojson_url": reverse(
                "events:event_program_item_geojson",
                kwargs={
                    "destination_slug": destination.slug,
                    "event_slug": event.slug,
                    "activity_slug": item.slug,
                },
            ),
        }
        context.update(
            build_seo_context(
                request,
                title=title,
                description=meta_description,
                path=canonical_path,
                image_url=image_url,
                seo_type="article",
                schema={
                    "@context": "https://schema.org",
                    "@type": "WebPage",
                    "name": title,
                    "description": meta_description,
                    "url": canonical_url,
                    "isPartOf": {
                        "@type": "WebPage",
                        "name": event.title,
                        "url": absolute_url(request, event.get_absolute_url()),
                    },
                },
            )
        )
        return render(request, self.template_name, context)


class EventProgramItemGeoJSONView(View):
    def get(self, request, destination_slug, event_slug, activity_slug):
        item = _get_public_program_item(destination_slug, event_slug, activity_slug)
        features = []

        if item.route_geometry:
            features.append(
                {
                    "type": "Feature",
                    "geometry": json.loads(item.route_geometry.geojson),
                    "properties": {
                        "feature_type": "route",
                        "name": item.title,
                    },
                }
            )
        if item.start_location:
            features.append(
                _point_feature(
                    item.start_location,
                    point_type=EventProgramPoint.PointType.START,
                    name=item.start_point or "Punto de salida",
                )
            )
        if item.end_location:
            features.append(
                _point_feature(
                    item.end_location,
                    point_type=EventProgramPoint.PointType.FINISH,
                    name=item.end_point or "Punto de llegada",
                )
            )
        for point in item.public_route_points:
            features.append(
                _point_feature(
                    point.location,
                    point_type=point.point_type,
                    name=point.name,
                    description=point.description,
                )
            )

        response = JsonResponse(
            {"type": "FeatureCollection", "features": features},
            content_type="application/geo+json",
        )
        response["X-Robots-Tag"] = "noindex"
        return response


def _get_public_program_item(destination_slug, event_slug, activity_slug):
    public_points = EventProgramPoint.objects.filter(is_active=True).order_by(
        "order", "name"
    )
    return get_object_or_404(
        EventProgramItem.objects.select_related(
            "event_day",
            "event_day__event",
            "event_day__event__destination",
            "place",
        ).prefetch_related(
            Prefetch("route_points", queryset=public_points, to_attr="public_route_points")
        ),
        event_day__event__destination__slug=destination_slug,
        event_day__event__destination__is_active=True,
        event_day__event__slug=event_slug,
        event_day__event__is_active=True,
        event_day__is_active=True,
        slug=activity_slug,
        has_detail_page=True,
        is_active=True,
    )


def _point_feature(location, *, point_type, name, description=""):
    return {
        "type": "Feature",
        "geometry": json.loads(location.geojson),
        "properties": {
            "feature_type": "point",
            "point_type": point_type,
            "name": name,
            "description": description,
        },
    }


def _get_program_item_status(item, now=None):
    today = timezone.localdate()
    if item.event_day.date != today:
        return ""
    local_now = timezone.localtime(now) if now else timezone.localtime()
    start_at, end_at = _get_program_item_window(item.event_day, item)
    if start_at and end_at and start_at <= local_now < end_at:
        return "now"
    return "today"


def _build_program_context(event, selected_date="", now=None):
    program_days = list(event.public_program_days)
    today = timezone.localdate()
    local_now = timezone.localtime(now) if now else timezone.localtime()
    today_day = next((day for day in program_days if day.date == today), None)

    requested_date = parse_date(selected_date) if selected_date else None
    selected_day = next(
        (day for day in program_days if requested_date and day.date == requested_date),
        None,
    )
    if selected_day is None and today_day is not None:
        selected_day = today_day
    if selected_day is None and program_days:
        selected_day = next(
            (day for day in program_days if day.date >= today),
            program_days[-1],
        )

    sections = {
        "now": [],
        "soon": [],
        "later": [],
        "started": [],
        "finished": [],
        "unscheduled": [],
    }
    for day in program_days:
        for item in day.public_program_items:
            start_at, end_at = _get_program_item_window(day, item)
            if day.date == today and start_at is None:
                sections["unscheduled"].append(item)
                continue
            if start_at and end_at and start_at <= local_now < end_at:
                sections["now"].append(item)
                continue
            if day.date != today or start_at is None:
                continue
            if start_at > local_now:
                bucket = "soon" if start_at <= local_now + timedelta(hours=3) else "later"
                sections[bucket].append(item)
            elif end_at is None:
                sections["started"].append(item)
            else:
                sections["finished"].append(item)

    upcoming_today = sections["soon"] + sections["later"]
    all_items = [
        item
        for day in program_days
        for item in day.public_program_items
    ]
    return {
        "today_date": today,
        "today_program_day": today_day,
        "today_sections": sections,
        "show_today_section": bool(today_day or sections["now"]),
        "next_program_item": upcoming_today[0] if upcoming_today else None,
        "selected_program_day": selected_day,
        "featured_program_items": [item for item in all_items if item.is_featured],
        "route_program_items": [
            item
            for item in all_items
            if item.route_summary or item.start_point or item.end_point
        ],
        "artist_nights": [
            item
            for item in all_items
            if item.category == EventProgramItem.Category.NIGHTLIFE
        ],
    }


def _get_program_item_window(day, item):
    if not item.start_time:
        return None, None
    current_timezone = timezone.get_current_timezone()
    start_at = timezone.make_aware(
        datetime.combine(day.date, item.start_time),
        current_timezone,
    )
    end_at = None
    if item.end_time:
        end_at = timezone.make_aware(
            datetime.combine(day.date, item.end_time),
            current_timezone,
        )
        if end_at <= start_at:
            end_at += timedelta(days=1)
    return start_at, end_at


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
