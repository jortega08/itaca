from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.places.models import Place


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
