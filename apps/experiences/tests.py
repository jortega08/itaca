import json
import re

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.places.models import Category, Place

from .models import Experience


class ExperienceModelTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        self.category = Category.objects.create(name="Naturaleza")
        self.place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Piscina El Descanso",
        )

    def test_creates_experience_for_destination(self):
        experience = Experience.objects.create(
            destination=self.destination,
            title="Experiencia de cacao local",
        )

        self.assertEqual(experience.destination, self.destination)
        self.assertEqual(str(experience), "Experiencia de cacao local — Villanueva")

    def test_generates_slug_from_title(self):
        experience = Experience.objects.create(
            destination=self.destination,
            title="Experiencia de cacao local",
        )

        self.assertEqual(experience.slug, "experiencia-de-cacao-local")

    def test_experience_slug_is_unique_per_destination(self):
        Experience.objects.create(
            destination=self.destination,
            title="Experiencia de cacao",
            slug="experiencia-de-cacao",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Experience.objects.create(
                    destination=self.destination,
                    title="Otra experiencia",
                    slug="experiencia-de-cacao",
                )

    def test_get_absolute_url_returns_destination_scoped_url(self):
        experience = Experience.objects.create(
            destination=self.destination,
            title="Experiencia de cacao",
            slug="experiencia-de-cacao",
        )

        self.assertEqual(
            experience.get_absolute_url(),
            "/destinos/villanueva-casanare/experiencias/experiencia-de-cacao/",
        )

    def test_get_whatsapp_url_cleans_number(self):
        experience = Experience.objects.create(
            destination=self.destination,
            title="Experiencia de cacao",
            contact_whatsapp="+57 (300) 300-0001",
        )

        self.assertEqual(experience.get_whatsapp_url(), "https://wa.me/573003000001")

    def test_get_google_maps_url_uses_coordinates(self):
        experience = Experience.objects.create(
            destination=self.destination,
            title="Caminata natural",
            latitude="4.616480",
            longitude="-72.936100",
        )

        self.assertEqual(
            experience.get_google_maps_url(),
            "https://www.google.com/maps?q=4.616480,-72.936100",
        )

    def test_clean_fails_when_place_belongs_to_another_destination(self):
        other_destination = Destination.objects.create(
            name="Yopal",
            department="Casanare",
            is_active=True,
        )
        experience = Experience(
            destination=other_destination,
            place=self.place,
            title="Experiencia cruzada",
        )

        with self.assertRaises(ValidationError):
            experience.full_clean()


class ExperiencePublicViewTests(TestCase):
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
        self.category = Category.objects.create(name="Piscinas")
        self.place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Piscina El Descanso",
            short_description="Lugar asociado de prueba.",
        )
        self.featured_experience = Experience.objects.create(
            destination=self.destination,
            place=self.place,
            title="Tarde familiar de piscina",
            slug="tarde-familiar-de-piscina",
            short_description="Experiencia familiar ficticia.",
            description="Actividad para probar filtros y detalle de experiencias.",
            experience_type=Experience.ExperienceType.FAMILY,
            duration="3 horas",
            recommended_for="Familias con ninos",
            price_reference="Desde $30.000",
            meeting_point="Piscina El Descanso",
            is_featured=True,
            is_active=True,
        )
        self.nature_experience = Experience.objects.create(
            destination=self.destination,
            title="Caminata natural por la sabana",
            slug="caminata-natural-por-la-sabana",
            short_description="Experiencia natural ficticia.",
            description="Actividad de naturaleza para visitantes.",
            experience_type=Experience.ExperienceType.NATURE,
            duration="Medio dia",
            recommended_for="Turistas de naturaleza",
            price_reference="Consultar",
            is_active=True,
        )
        self.inactive_experience = Experience.objects.create(
            destination=self.destination,
            title="Experiencia Inactiva",
            slug="experiencia-inactiva",
            experience_type=Experience.ExperienceType.CULTURE,
            is_active=False,
        )
        self.other_destination_experience = Experience.objects.create(
            destination=self.other_destination,
            title="Experiencia de Otro Destino",
            slug="experiencia-de-otro-destino",
            experience_type=Experience.ExperienceType.GASTRONOMY,
            is_active=True,
        )

    def get_list_url(self, destination=None):
        destination = destination or self.destination
        return reverse(
            "experiences:experience_list",
            kwargs={"destination_slug": destination.slug},
        )

    def get_detail_url(self, experience=None, destination=None):
        experience = experience or self.featured_experience
        destination = destination or experience.destination
        return reverse(
            "experiences:experience_detail",
            kwargs={
                "destination_slug": destination.slug,
                "experience_slug": experience.slug,
            },
        )

    def test_experience_list_returns_200_for_active_destination(self):
        response = self.client.get(self.get_list_url())

        self.assertEqual(response.status_code, 200)

    def test_experience_list_returns_404_for_inactive_destination(self):
        response = self.client.get(self.get_list_url(self.inactive_destination))

        self.assertEqual(response.status_code, 404)

    def test_experience_list_shows_only_active_experiences_for_current_destination(self):
        response = self.client.get(self.get_list_url())

        self.assertContains(response, "Tarde familiar de piscina")
        self.assertContains(response, "Caminata natural por la sabana")
        self.assertNotContains(response, "Experiencia Inactiva")
        self.assertNotContains(response, "Experiencia de Otro Destino")

    def test_text_filter_works(self):
        response = self.client.get(self.get_list_url(), {"q": "familias"})

        self.assertContains(response, "Tarde familiar de piscina")
        self.assertNotContains(response, "Caminata natural por la sabana")

    def test_type_filter_works(self):
        response = self.client.get(
            self.get_list_url(),
            {"type": Experience.ExperienceType.NATURE},
        )

        self.assertContains(response, "Caminata natural por la sabana")
        self.assertNotContains(response, "Tarde familiar de piscina")

    def test_featured_filter_works(self):
        response = self.client.get(self.get_list_url(), {"featured": "1"})

        self.assertContains(response, "Tarde familiar de piscina")
        self.assertNotContains(response, "Caminata natural por la sabana")

    def test_experience_detail_returns_200_for_active_experience(self):
        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)

    def test_experience_detail_returns_404_for_inactive_experience(self):
        response = self.client.get(self.get_detail_url(self.inactive_experience))

        self.assertEqual(response.status_code, 404)

    def test_experience_detail_returns_404_for_experience_from_another_destination(self):
        response = self.client.get(
            self.get_detail_url(
                experience=self.other_destination_experience,
                destination=self.destination,
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_experience_detail_shows_experience_information(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Tarde familiar de piscina")
        self.assertContains(response, "3 horas")
        self.assertContains(response, "Familiar")
        self.assertContains(response, "Experiencia familiar ficticia.")

    def test_experience_detail_includes_valid_schema(self):
        response = self.client.get(self.get_detail_url())
        schema = _extract_json_ld(response)

        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "TouristAttraction")
        self.assertEqual(schema["name"], "Tarde familiar de piscina")
        self.assertEqual(schema["isPartOf"]["name"], "Villanueva")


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
