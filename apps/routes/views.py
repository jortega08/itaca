from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404, render
from django.views import View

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
        context = {
            "destination": destination,
            "route": route,
            "stops": stops,
            "related_routes": related_routes,
            "meta_description": (
                route.short_description
                or _truncate_meta_description(route.description)
                or "Consulta esta ruta sugerida en Ítaca para recorrer el destino de forma organizada."
            ),
        }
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


def _truncate_meta_description(value):
    if not value:
        return ""

    clean_value = " ".join(value.split())
    if len(clean_value) <= 155:
        return clean_value

    return f"{clean_value[:152].rstrip()}..."
