import json
import re

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.places.models import Category, Place

from .models import Route, RouteStop


class RouteModelTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

    def test_creates_route_for_destination(self):
        route = Route.objects.create(
            destination=self.destination,
            title="Plan familiar de un dia",
        )

        self.assertEqual(route.destination, self.destination)
        self.assertEqual(str(route), "Plan familiar de un dia — Villanueva")

    def test_generates_slug_from_title(self):
        route = Route.objects.create(
            destination=self.destination,
            title="Ruta de sabores locales",
        )

        self.assertEqual(route.slug, "ruta-de-sabores-locales")

    def test_route_slug_is_unique_per_destination(self):
        Route.objects.create(
            destination=self.destination,
            title="Ruta de sabores",
            slug="ruta-de-sabores",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Route.objects.create(
                    destination=self.destination,
                    title="Otra ruta",
                    slug="ruta-de-sabores",
                )

    def test_get_absolute_url_returns_destination_scoped_url(self):
        route = Route.objects.create(
            destination=self.destination,
            title="Ruta de sabores",
            slug="ruta-de-sabores",
        )

        self.assertEqual(
            route.get_absolute_url(),
            "/destinos/villanueva-casanare/rutas/ruta-de-sabores/",
        )


class RouteStopModelTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        self.category = Category.objects.create(name="Restaurantes")
        self.place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Restaurante Sabor de Itaca",
        )
        self.route = Route.objects.create(
            destination=self.destination,
            title="Plan familiar",
        )

    def test_creates_route_stop_for_route(self):
        stop = RouteStop.objects.create(
            route=self.route,
            place=self.place,
            title="Almuerzo local",
            order=1,
        )

        self.assertEqual(stop.route, self.route)
        self.assertEqual(stop.place, self.place)
        self.assertEqual(str(stop), "1. Almuerzo local — Plan familiar")

    def test_route_stops_order_by_order(self):
        RouteStop.objects.create(route=self.route, title="Segunda parada", order=2)
        RouteStop.objects.create(route=self.route, title="Primera parada", order=1)

        self.assertEqual(
            list(self.route.stops.values_list("title", flat=True)),
            ["Primera parada", "Segunda parada"],
        )

    def test_route_stop_order_is_unique_per_route(self):
        RouteStop.objects.create(route=self.route, title="Primera parada", order=1)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                RouteStop.objects.create(route=self.route, title="Otra parada", order=1)


class RoutePublicViewTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        self.inactive_destination = Destination.objects.create(
            name="Destino Oculto",
            department="Meta",
            is_active=False,
        )
        self.other_destination = Destination.objects.create(
            name="Yopal",
            department="Casanare",
            is_active=True,
        )
        self.category = Category.objects.create(name="Restaurantes")
        self.place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Sabana Cafe Local",
        )
        self.featured_route = Route.objects.create(
            destination=self.destination,
            title="Plan familiar de un dia",
            slug="plan-familiar-de-un-dia",
            short_description="Plan familiar ficticio con comida local.",
            description="Ruta ficticia para probar busqueda por familias.",
            route_type=Route.RouteType.FAMILY,
            duration="1 dia",
            difficulty=Route.Difficulty.LOW,
            recommended_for="Familias con ninos",
            is_featured=True,
            is_active=True,
        )
        RouteStop.objects.create(
            route=self.featured_route,
            place=self.place,
            title="Desayuno local",
            description="Primera parada ficticia.",
            order=1,
            estimated_time="1 hora",
        )
        self.nature_route = Route.objects.create(
            destination=self.destination,
            title="Atardecer y naturaleza",
            slug="atardecer-y-naturaleza",
            short_description="Ruta natural ficticia.",
            route_type=Route.RouteType.NATURE,
            duration="3 horas",
            difficulty=Route.Difficulty.MEDIUM,
            recommended_for="Turistas de naturaleza",
            is_active=True,
        )
        self.inactive_route = Route.objects.create(
            destination=self.destination,
            title="Ruta Inactiva",
            slug="ruta-inactiva",
            route_type=Route.RouteType.CULTURAL,
            is_active=False,
        )
        self.other_destination_route = Route.objects.create(
            destination=self.other_destination,
            title="Ruta de Otro Destino",
            slug="ruta-de-otro-destino",
            route_type=Route.RouteType.GENERAL,
            is_active=True,
        )

    def get_list_url(self, destination=None):
        destination = destination or self.destination
        return reverse("routes:route_list", kwargs={"destination_slug": destination.slug})

    def get_detail_url(self, route=None, destination=None):
        route = route or self.featured_route
        destination = destination or route.destination
        return reverse(
            "routes:route_detail",
            kwargs={
                "destination_slug": destination.slug,
                "route_slug": route.slug,
            },
        )

    def test_route_list_returns_200_for_active_destination(self):
        response = self.client.get(self.get_list_url())

        self.assertEqual(response.status_code, 200)

    def test_route_list_returns_404_for_inactive_destination(self):
        response = self.client.get(self.get_list_url(self.inactive_destination))

        self.assertEqual(response.status_code, 404)

    def test_route_list_shows_only_active_routes_for_current_destination(self):
        response = self.client.get(self.get_list_url())

        self.assertContains(response, "Plan familiar de un dia")
        self.assertContains(response, "Atardecer y naturaleza")
        self.assertNotContains(response, "Ruta Inactiva")
        self.assertNotContains(response, "Ruta de Otro Destino")

    def test_text_filter_works(self):
        response = self.client.get(self.get_list_url(), {"q": "familias"})

        self.assertContains(response, "Plan familiar de un dia")
        self.assertNotContains(response, "Atardecer y naturaleza")

    def test_type_filter_works(self):
        response = self.client.get(
            self.get_list_url(),
            {"type": Route.RouteType.NATURE},
        )

        self.assertContains(response, "Atardecer y naturaleza")
        self.assertNotContains(response, "Plan familiar de un dia")

    def test_difficulty_filter_works(self):
        response = self.client.get(
            self.get_list_url(),
            {"difficulty": Route.Difficulty.MEDIUM},
        )

        self.assertContains(response, "Atardecer y naturaleza")
        self.assertNotContains(response, "Plan familiar de un dia")

    def test_route_detail_returns_200_for_active_route(self):
        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)

    def test_route_detail_returns_404_for_inactive_route(self):
        response = self.client.get(self.get_detail_url(self.inactive_route))

        self.assertEqual(response.status_code, 404)

    def test_route_detail_returns_404_for_route_from_another_destination(self):
        response = self.client.get(
            self.get_detail_url(
                route=self.other_destination_route,
                destination=self.destination,
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_route_detail_shows_route_information_and_stops(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Plan familiar de un dia")
        self.assertContains(response, "1 dia")
        self.assertContains(response, "Baja")
        self.assertContains(response, "Desayuno local")

    def test_route_detail_includes_article_schema(self):
        response = self.client.get(self.get_detail_url())
        schema = _extract_json_ld(response)

        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "Article")
        self.assertEqual(schema["headline"], "Plan familiar de un dia")
        self.assertEqual(schema["about"], "Villanueva")


def _extract_json_ld(response):
    html = response.content.decode()
    match = re.search(
        r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
        html,
        re.S,
    )
    if not match:
        raise AssertionError("No JSON-LD script found in response.")

    return json.loads(match.group(1))
