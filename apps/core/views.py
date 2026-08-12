from datetime import timedelta

from django.db.models import Count, Q
from django.db.models.functions import Coalesce
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.views import View
from django.views.generic import TemplateView

from apps.core.dates import get_current_or_next_weekend_window
from apps.core.seo import SITE_NAME, SITE_SLOGAN, absolute_url, build_seo_context
from apps.destinations.models import Destination
from apps.events.models import Event
from apps.experiences.models import Experience
from apps.places.models import Place
from apps.routes.models import Route


REGION_DESCRIPTIONS = {
    Destination.Region.ANDEAN: "Montañas, pueblos y cultura entre cordilleras.",
    Destination.Region.CARIBBEAN: "Mar, música, patrimonio y sabores del Caribe.",
    Destination.Region.PACIFIC: "Selva, océano y memoria afrocolombiana.",
    Destination.Region.ORINOQUIA: "Llanos que parecen no terminar.",
    Destination.Region.AMAZON: "Ríos, selva y biodiversidad incomparable.",
    Destination.Region.INSULAR: "Islas, arrecifes y cultura del mar.",
}


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        weekend_start, weekend_end = get_current_or_next_weekend_window(today)
        horizon = today + timedelta(days=30)
        active_events = (
            Event.objects.active()
            .filter(destination__is_active=True)
            .select_related("destination")
            .annotate(effective_end=Coalesce("end_date", "start_date"))
        )

        ongoing_events = list(
            active_events.filter(start_date__lte=today, effective_end__gte=today)
            .order_by("-is_featured", "effective_end", "title")[:6]
        )
        ongoing_ids = [event.pk for event in ongoing_events]
        weekend_events = list(
            active_events.filter(
                start_date__lte=weekend_end,
                effective_end__gte=weekend_start,
            )
            .exclude(pk__in=ongoing_ids)
            .order_by("-is_featured", "start_date", "title")[:8]
        )
        shown_ids = ongoing_ids + [event.pk for event in weekend_events]
        upcoming_events = list(
            active_events.filter(
                start_date__gt=weekend_end,
                start_date__lte=horizon,
            )
            .exclude(pk__in=shown_ids)
            .order_by("-is_featured", "start_date", "title")[:8]
        )

        activity_filter = Q(
            events__is_active=True,
            events__start_date__lte=horizon,
        ) & (
            Q(events__end_date__gte=today)
            | Q(events__end_date__isnull=True, events__start_date__gte=today)
        )
        active_destinations = Destination.objects.filter(is_active=True)
        active_destination_cards = list(
            active_destinations.annotate(
                upcoming_events_count=Count("events", filter=activity_filter, distinct=True)
            )
            .filter(upcoming_events_count__gt=0)
            .order_by("-upcoming_events_count", "-is_featured", "name")[:6]
        )

        destination_region_counts = {
            row["region"]: row["total"]
            for row in active_destinations.exclude(region="")
            .values("region")
            .annotate(total=Count("id"))
        }
        event_region_counts = {
            row["destination__region"]: row["total"]
            for row in active_events.filter(effective_end__gte=today)
            .exclude(destination__region="")
            .values("destination__region")
            .annotate(total=Count("id"))
        }
        regions = [
            {
                "value": value,
                "label": label,
                "description": REGION_DESCRIPTIONS[value],
                "destinations_count": destination_region_counts.get(value, 0),
                "events_count": event_region_counts.get(value, 0),
            }
            for value, label in Destination.Region.choices
        ]

        has_temporal_events = bool(ongoing_events or weekend_events or upcoming_events)
        context.update(
            {
                "ongoing_events": ongoing_events,
                "weekend_events": weekend_events,
                "upcoming_events": upcoming_events,
                "weekend_start": weekend_start,
                "weekend_end": weekend_end,
                "activity_destinations": active_destination_cards,
                "regions": regions,
                "has_temporal_events": has_temporal_events,
                "fallback_routes": (
                    []
                    if has_temporal_events
                    else list(
                        Route.objects.filter(is_active=True, destination__is_active=True)
                        .select_related("destination")
                        .order_by("-is_featured", "title")[:3]
                    )
                ),
                "fallback_experiences": (
                    []
                    if has_temporal_events
                    else list(
                        Experience.objects.filter(
                            is_active=True, destination__is_active=True
                        )
                        .select_related("destination", "place")
                        .order_by("-is_featured", "title")[:3]
                    )
                ),
            }
        )

        canonical_url = absolute_url(self.request, "/")
        context.update(
            build_seo_context(
                self.request,
                title="Ítaca — Eventos, destinos y planes para viajar por Colombia",
                description=(
                    "Descubre fiestas, festivales, destinos, rutas, lugares y planes "
                    "para viajar por Colombia. Encuentra qué hacer este fin de semana con Ítaca."
                ),
                path="/",
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "WebSite",
                    "name": SITE_NAME,
                    "description": "Radar turístico para descubrir Colombia según el momento.",
                    "url": canonical_url,
                    "potentialAction": {
                        "@type": "SearchAction",
                        "target": f"{canonical_url.rstrip('/')}/buscar/?q={{search_term_string}}",
                        "query-input": "required name=search_term_string",
                    },
                    "publisher": {
                        "@type": "Organization",
                        "name": SITE_NAME,
                        "url": canonical_url,
                        "slogan": SITE_SLOGAN,
                    },
                },
            )
        )
        return context


class GlobalSearchView(View):
    template_name = "core/search_results.html"
    query_max_length = 120

    def get(self, request):
        query = request.GET.get("q", "").strip()[: self.query_max_length]
        results = self._search(query) if query else self._empty_results()
        total_results = sum(len(items) for items in results.values())
        canonical_path = reverse("core:global_search")
        context = {
            "query": query,
            "query_max_length": self.query_max_length,
            "total_results": total_results,
            **results,
        }
        context.update(
            build_seo_context(
                request,
                title=(f'Resultados para “{query}” — Ítaca' if query else "Buscar en Ítaca"),
                description="Busca eventos, destinos, lugares, rutas y experiencias en Ítaca.",
                path=canonical_path,
                seo_type="website",
            )
        )
        context["seo_robots"] = "noindex,follow"
        return render(request, self.template_name, context)

    def _search(self, query):
        query_token = slugify(query)
        event_filter = (
            Q(title__icontains=query)
            | Q(subtitle__icontains=query)
            | Q(short_intro__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
            | Q(organizer_name__icontains=query)
            | Q(destination__name__icontains=query)
        )
        place_filter = (
            Q(name__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
            | Q(destination__name__icontains=query)
        )
        route_filter = (
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
            | Q(destination__name__icontains=query)
        )
        experience_filter = (
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
            | Q(destination__name__icontains=query)
        )
        if query_token:
            event_filter |= Q(category__icontains=query_token)
            place_filter |= Q(category__slug__icontains=query_token)
            route_filter |= Q(route_type__icontains=query_token)
            experience_filter |= Q(experience_type__icontains=query_token)

        return {
            "event_results": list(
                Event.objects.active()
                .filter(destination__is_active=True)
                .filter(event_filter)
                .select_related("destination")
                .order_by("-is_featured", "start_date", "title")[:12]
            ),
            "destination_results": list(
                Destination.objects.filter(is_active=True)
                .filter(
                    Q(name__icontains=query)
                    | Q(department__icontains=query)
                    | Q(region__icontains=query)
                    | Q(short_description__icontains=query)
                )
                .order_by("-is_featured", "name")[:12]
            ),
            "place_results": list(
                Place.objects.filter(
                    is_active=True,
                    destination__is_active=True,
                    category__is_active=True,
                )
                .filter(place_filter)
                .select_related("destination", "category")
                .order_by("-is_featured", "name")[:12]
            ),
            "route_results": list(
                Route.objects.filter(is_active=True, destination__is_active=True)
                .filter(route_filter)
                .select_related("destination")
                .order_by("-is_featured", "title")[:12]
            ),
            "experience_results": list(
                Experience.objects.filter(is_active=True, destination__is_active=True)
                .filter(experience_filter)
                .select_related("destination", "place")
                .order_by("-is_featured", "title")[:12]
            ),
        }

    def _empty_results(self):
        return {
            "event_results": [],
            "destination_results": [],
            "place_results": [],
            "route_results": [],
            "experience_results": [],
        }


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap"))
    lines = [
        "User-agent: *",
        "Allow: /",
        "",
        "Disallow: /admin/",
        "Disallow: /django-admin/",
        "Disallow: /destinos/*/mapa/puntos/",
        "Disallow: /destinos/*/lugares/*/contacto/",
        "Disallow: /destinos/*/lugares/*/qr/",
        "Disallow: /destinos/*/lugares/*/promocion/",
        "",
        f"Sitemap: {sitemap_url}",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


def healthz(request):
    return JsonResponse({"status": "ok"})
