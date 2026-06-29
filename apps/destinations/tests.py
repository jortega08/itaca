from django.test import TestCase
from django.urls import reverse

from .models import Destination


class DestinationModelTests(TestCase):
    def test_creates_destination(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            short_description="Destino piloto de desarrollo.",
        )

        self.assertEqual(str(destination), "Villanueva, Casanare")
        self.assertEqual(destination.country, "Colombia")

    def test_generates_slug_from_name_and_department(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
        )

        self.assertEqual(destination.slug, "villanueva-casanare")

    def test_get_absolute_url(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
        )

        self.assertEqual(destination.get_absolute_url(), "/destinos/villanueva-casanare/")


class DestinationListViewTests(TestCase):
    def test_destination_list_returns_200(self):
        response = self.client.get(reverse("destinations:destination_list"))

        self.assertEqual(response.status_code, 200)

    def test_destination_list_shows_active_destinations(self):
        Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            short_description="Destino activo para listar.",
            is_active=True,
        )

        response = self.client.get(reverse("destinations:destination_list"))

        self.assertContains(response, "Villanueva")
        self.assertContains(response, "Destino activo para listar.")

    def test_destination_list_hides_inactive_destinations(self):
        Destination.objects.create(
            name="Destino Inactivo",
            department="Cundinamarca",
            is_active=False,
        )

        response = self.client.get(reverse("destinations:destination_list"))

        self.assertNotContains(response, "Destino Inactivo")

    def test_destination_list_shows_empty_state(self):
        response = self.client.get(reverse("destinations:destination_list"))

        self.assertContains(
            response,
            "Todavía no hay destinos disponibles. Muy pronto empezará el viaje.",
        )

    def test_destination_list_links_to_detail(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

        response = self.client.get(reverse("destinations:destination_list"))

        self.assertContains(response, f'href="{destination.get_absolute_url()}"')


class DestinationDetailViewTests(TestCase):
    def test_destination_detail_returns_200_for_active_destination(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertEqual(response.status_code, 200)

    def test_destination_detail_returns_404_for_inactive_destination(self):
        destination = Destination.objects.create(
            name="Destino Inactivo",
            department="Casanare",
            is_active=False,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertEqual(response.status_code, 404)

    def test_destination_detail_shows_basic_identity(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            country="Colombia",
            tourism_slogan="El viaje empieza en el sur de Casanare",
            short_description="Naturaleza, descanso y cultura llanera.",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(response, "Villanueva")
        self.assertContains(response, "Casanare")
        self.assertContains(response, "Colombia")
        self.assertContains(response, "El viaje empieza en el sur de Casanare")
        self.assertContains(response, "Naturaleza, descanso y cultura llanera.")

    def test_destination_detail_shows_narrative_content_when_available(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            description="Descripcion amplia del destino.",
            history_summary="Historia local de prueba.",
            cultural_identity="Cultura llanera de prueba.",
            visual_theme="Sabana, agua y atardeceres.",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(response, "Sobre este destino")
        self.assertContains(response, "Descripcion amplia del destino.")
        self.assertContains(response, "Historia local de prueba.")
        self.assertContains(response, "Cultura llanera de prueba.")
        self.assertContains(response, "Sabana, agua y atardeceres.")
