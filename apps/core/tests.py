from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination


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
