from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.events.models import Event
from apps.experiences.models import Experience
from apps.places.models import Place
from apps.routes.models import Route, RouteStop


class HomeViewTests(TestCase):
    def test_home_returns_200(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)

    def test_home_shows_brand(self):
        response = self.client.get(reverse("core:home"))

        self.assertContains(response, "Ítaca")

    def test_home_shows_active_destinations(self):
        Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            short_description="Destino activo de prueba.",
            is_active=True,
        )

        response = self.client.get(reverse("core:home"))

        self.assertContains(response, "Villanueva")
        self.assertContains(response, "Destino activo de prueba.")

    def test_home_hides_inactive_destinations(self):
        Destination.objects.create(
            name="Destino Oculto",
            department="Meta",
            is_active=False,
        )

        response = self.client.get(reverse("core:home"))

        self.assertNotContains(response, "Destino Oculto")


class SeedItacaBaseCommandTests(TestCase):
    def run_seed(self):
        call_command("seed_itaca_base", stdout=StringIO())

    def test_seed_creates_pilot_destination_with_coordinates(self):
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")

        self.assertEqual(destination.name, "Villanueva")
        self.assertIsNotNone(destination.latitude)
        self.assertIsNotNone(destination.longitude)
        self.assertIsNotNone(destination.location)

    def test_seed_creates_six_development_places_with_coordinates(self):
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")
        places = Place.objects.filter(destination=destination, is_active=True)

        self.assertEqual(places.count(), 6)
        self.assertEqual(places.filter(latitude__isnull=False).count(), 6)
        self.assertEqual(places.filter(longitude__isnull=False).count(), 6)
        self.assertEqual(places.filter(location__isnull=False).count(), 6)

    def test_seed_twice_does_not_duplicate_destinations(self):
        self.run_seed()
        self.run_seed()

        self.assertEqual(
            Destination.objects.filter(slug="villanueva-casanare").count(),
            1,
        )

    def test_seed_twice_does_not_duplicate_places(self):
        self.run_seed()
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")

        self.assertEqual(Place.objects.filter(destination=destination).count(), 6)

    def test_seed_creates_development_events(self):
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")
        events = Event.objects.filter(destination=destination, is_active=True)

        self.assertEqual(events.count(), 4)
        self.assertTrue(events.filter(slug="festival-local-de-sabores-llaneros").exists())

    def test_seed_twice_does_not_duplicate_events(self):
        self.run_seed()
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")

        self.assertEqual(Event.objects.filter(destination=destination).count(), 4)

    def test_seed_creates_development_routes_with_stops(self):
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")
        routes = Route.objects.filter(destination=destination, is_active=True)

        self.assertEqual(routes.count(), 3)
        self.assertEqual(RouteStop.objects.filter(route__destination=destination).count(), 10)
        self.assertTrue(routes.filter(slug="plan-familiar-de-un-dia-en-villanueva").exists())

    def test_seed_twice_does_not_duplicate_routes_or_stops(self):
        self.run_seed()
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")

        self.assertEqual(Route.objects.filter(destination=destination).count(), 3)
        self.assertEqual(RouteStop.objects.filter(route__destination=destination).count(), 10)

    def test_seed_creates_development_experiences(self):
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")
        experiences = Experience.objects.filter(destination=destination, is_active=True)

        self.assertEqual(experiences.count(), 4)
        self.assertTrue(experiences.filter(slug="experiencia-de-cacao-local").exists())

    def test_seed_twice_does_not_duplicate_experiences(self):
        self.run_seed()
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")

        self.assertEqual(Experience.objects.filter(destination=destination).count(), 4)


class PublicRouteSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_itaca_base", stdout=StringIO())

    def test_public_routes_return_200(self):
        urls = [
            "/",
            "/destinos/",
            "/destinos/villanueva-casanare/",
            "/destinos/villanueva-casanare/lugares/",
            "/destinos/villanueva-casanare/mapa/",
            "/destinos/villanueva-casanare/eventos/",
            "/destinos/villanueva-casanare/rutas/",
            "/destinos/villanueva-casanare/experiencias/",
            "/registrar-negocio/",
            "/destinos/villanueva-casanare/registrar-negocio/",
            "/registrar-negocio/gracias/",
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
