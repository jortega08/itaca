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

from .models import Route


class RouteListView(View):
    template_name = "routes/route_list.html"

    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        current_filters = self._get_current_filters(request)
        routes = self._get_routes(destination, current_filters)
        context = {
            "destination": destination,
            "routes": routes,
            "route_types": _get_route_types_for_destination(destination),
            "difficulties": _get_difficulties_for_destination(destination),
            "current_filters": current_filters,
            "has_active_filters": any(current_filters.values()),
            "results_count": routes.count(),
        }
        title = f"Rutas en {destination.name}, {destination.department} — Ítaca"
        description = (
            f"Explora rutas, planes sugeridos y recorridos turísticos en "
            f"{destination.name}, {destination.department}, dentro de Ítaca."
        )
        canonical_path = reverse(
            "routes:route_list",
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
            "difficulty": request.GET.get("difficulty", "").strip(),
        }

    def _get_routes(self, destination, filters):
        routes = Route.objects.filter(destination=destination, is_active=True).order_by(
            "-is_featured",
            "title",
        )

        if filters["q"]:
            query = filters["q"]
            routes = routes.filter(
                Q(title__icontains=query)
                | Q(short_description__icontains=query)
                | Q(description__icontains=query)
                | Q(recommended_for__icontains=query)
                | Q(route_type__icontains=query)
            )

        if filters["type"]:
            routes = routes.filter(route_type=filters["type"])

        if filters["difficulty"]:
            routes = routes.filter(difficulty=filters["difficulty"])

        return routes


class RouteDetailView(View):
    template_name = "routes/route_detail.html"

    def get(self, request, destination_slug, route_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        route = get_object_or_404(
            Route.objects.select_related("destination").prefetch_related(
                "stops__place",
            ),
            destination=destination,
            slug=route_slug,
            is_active=True,
        )
        stops = route.stops.select_related("place").order_by("order")
        related_routes = (
            Route.objects.filter(destination=destination, is_active=True)
            .exclude(pk=route.pk)
            .annotate(
                same_type_order=Case(
                    When(route_type=route.route_type, then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                )
            )
            .order_by("same_type_order", "-is_featured", "title")[:3]
        )
        meta_description = (
            route.short_description
            or truncate_description(route.description)
            or "Consulta esta ruta sugerida en Ítaca para recorrer el destino de forma organizada."
        )
        meta_description = truncate_description(meta_description)
        canonical_url = absolute_url(request, route.get_absolute_url())
        image_url = image_absolute_url(request, route.cover_image)
        context = {
            "destination": destination,
            "route": route,
            "stops": stops,
            "related_routes": related_routes,
        }
        context.update(
            build_seo_context(
                request,
                title=f"{route.title} en {destination.name} — Ítaca",
                description=meta_description,
                path=route.get_absolute_url(),
                image_url=image_url,
                seo_type="article",
                schema={
                    "@context": "https://schema.org",
                    "@type": "Article",
                    "headline": route.title,
                    "description": meta_description,
                    "url": canonical_url,
                    "image": image_url,
                    "about": destination.name,
                },
            )
        )
        return render(request, self.template_name, context)


def _get_route_types_for_destination(destination):
    used_types = (
        Route.objects.filter(destination=destination, is_active=True)
        .order_by()
        .values_list("route_type", flat=True)
        .distinct()
    )
    labels = dict(Route.RouteType.choices)
    return [
        {
            "value": route_type,
            "label": labels.get(route_type, route_type),
        }
        for route_type in used_types
    ]


def _get_difficulties_for_destination(destination):
    used_difficulties = (
        Route.objects.filter(destination=destination, is_active=True)
        .order_by()
        .values_list("difficulty", flat=True)
        .distinct()
    )
    labels = dict(Route.Difficulty.choices)
    return [
        {
            "value": difficulty,
            "label": labels.get(difficulty, difficulty),
        }
        for difficulty in used_difficulties
        if difficulty
    ]

