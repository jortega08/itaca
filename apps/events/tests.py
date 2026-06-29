import json
import re
from datetime import date, timedelta

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination

from .models import Event


class EventModelTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

    def test_creates_event_for_destination(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Festival Local de Sabores Llaneros",
            start_date=date.today() + timedelta(days=10),
        )

        self.assertEqual(event.destination, self.destination)
        self.assertEqual(str(event), "Festival Local de Sabores Llaneros — Villanueva")

    def test_generates_slug_from_title(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Encuentro Cultural Itaca",
            start_date=date.today() + timedelta(days=10),
        )

        self.assertEqual(event.slug, "encuentro-cultural-itaca")

    def test_event_slug_is_unique_per_destination(self):
        Event.objects.create(
            destination=self.destination,
            title="Festival Local",
            slug="festival-local",
            start_date=date.today() + timedelta(days=10),
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Event.objects.create(
                    destination=self.destination,
                    title="Otro festival",
                    slug="festival-local",
                    start_date=date.today() + timedelta(days=20),
                )

    def test_get_absolute_url_returns_destination_scoped_url(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Festival Local",
            slug="festival-local",
            start_date=date.today() + timedelta(days=10),
        )

        self.assertEqual(
            event.get_absolute_url(),
            "/destinos/villanueva-casanare/eventos/festival-local/",
        )

    def test_is_upcoming_for_future_event(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Evento futuro",
            start_date=date.today() + timedelta(days=5),
        )

        self.assertTrue(event.is_upcoming())


class EventPublicViewTests(TestCase):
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
        self.future_event = Event.objects.create(
            destination=self.destination,
            title="Festival Local de Sabores Llaneros",
            slug="festival-local-de-sabores-llaneros",
            short_description="Sabores ficticios del llano.",
            description="Evento ficticio para probar busqueda por gastronomia.",
            start_date=date.today() + timedelta(days=20),
            location_name="Plazoleta ficticia",
            category=Event.Category.GASTRONOMY,
            is_featured=True,
            is_active=True,
        )
        self.culture_event = Event.objects.create(
            destination=self.destination,
            title="Encuentro Cultural Itaca",
            slug="encuentro-cultural-itaca",
            short_description="Cultura ficticia local.",
            start_date=date.today() + timedelta(days=30),
            category=Event.Category.CULTURE,
            is_active=True,
        )
        self.past_event = Event.objects.create(
            destination=self.destination,
            title="Mercado Pasado de Prueba",
            slug="mercado-pasado-de-prueba",
            short_description="Evento pasado ficticio.",
            start_date=date.today() - timedelta(days=20),
            category=Event.Category.LOCAL_COMMERCE,
            is_active=True,
        )
        self.inactive_event = Event.objects.create(
            destination=self.destination,
            title="Evento Inactivo",
            slug="evento-inactivo",
            start_date=date.today() + timedelta(days=15),
            category=Event.Category.MUSIC,
            is_active=False,
        )
        self.other_destination_event = Event.objects.create(
            destination=self.other_destination,
            title="Evento de Otro Destino",
            slug="evento-de-otro-destino",
            start_date=date.today() + timedelta(days=15),
            category=Event.Category.FAIR,
            is_active=True,
        )

    def get_list_url(self, destination=None):
        destination = destination or self.destination
        return reverse("events:event_list", kwargs={"destination_slug": destination.slug})

    def get_detail_url(self, event=None, destination=None):
        event = event or self.future_event
        destination = destination or event.destination
        return reverse(
            "events:event_detail",
            kwargs={
                "destination_slug": destination.slug,
                "event_slug": event.slug,
            },
        )

    def test_event_list_returns_200_for_active_destination(self):
        response = self.client.get(self.get_list_url())

        self.assertEqual(response.status_code, 200)

    def test_event_list_returns_404_for_inactive_destination(self):
        response = self.client.get(self.get_list_url(self.inactive_destination))

        self.assertEqual(response.status_code, 404)

    def test_event_list_shows_only_active_events_for_current_destination(self):
        response = self.client.get(self.get_list_url())

        self.assertContains(response, "Festival Local de Sabores Llaneros")
        self.assertContains(response, "Encuentro Cultural Itaca")
        self.assertNotContains(response, "Evento Inactivo")
        self.assertNotContains(response, "Evento de Otro Destino")

    def test_text_filter_works(self):
        response = self.client.get(self.get_list_url(), {"q": "gastronomia"})

        self.assertContains(response, "Festival Local de Sabores Llaneros")
        self.assertNotContains(response, "Encuentro Cultural Itaca")

    def test_category_filter_works(self):
        response = self.client.get(
            self.get_list_url(),
            {"category": Event.Category.CULTURE},
        )

        self.assertContains(response, "Encuentro Cultural Itaca")
        self.assertNotContains(response, "Festival Local de Sabores Llaneros")

    def test_upcoming_filter_works(self):
        response = self.client.get(self.get_list_url(), {"upcoming": "1"})

        self.assertContains(response, "Festival Local de Sabores Llaneros")
        self.assertNotContains(response, "Mercado Pasado de Prueba")

    def test_event_detail_returns_200_for_active_event(self):
        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)

    def test_event_detail_returns_404_for_inactive_event(self):
        response = self.client.get(self.get_detail_url(self.inactive_event))

        self.assertEqual(response.status_code, 404)

    def test_event_detail_returns_404_for_event_from_another_destination(self):
        response = self.client.get(
            self.get_detail_url(
                event=self.other_destination_event,
                destination=self.destination,
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_event_detail_shows_event_information(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Festival Local de Sabores Llaneros")
        self.assertContains(response, "Villanueva")
        self.assertContains(response, "Sabores ficticios del llano.")
        self.assertContains(response, self.future_event.start_date.strftime("%d/%m/%Y"))

    def test_event_detail_includes_event_schema(self):
        response = self.client.get(self.get_detail_url())
        schema = _extract_json_ld(response)

        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "Event")
        self.assertEqual(schema["name"], "Festival Local de Sabores Llaneros")
        self.assertEqual(schema["startDate"], self.future_event.start_date.isoformat())
        self.assertEqual(
            schema["eventAttendanceMode"],
            "https://schema.org/OfflineEventAttendanceMode",
        )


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
