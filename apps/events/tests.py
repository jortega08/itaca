import json
import re
from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.destinations.models import Destination
from apps.experiences.models import Experience
from apps.places.models import Category, Place
from apps.routes.models import Route

from .models import Event, EventDay, EventProgramItem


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

    def test_event_day_belongs_to_event_and_is_ordered_by_date_then_order(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Festival de tres días",
            start_date=date.today() + timedelta(days=2),
            end_date=date.today() + timedelta(days=4),
        )
        last_day = EventDay.objects.create(
            event=event, date=event.end_date, title="Último día", order=1
        )
        first_day = EventDay.objects.create(
            event=event, date=event.start_date, title="Primer día", order=2
        )

        self.assertEqual(list(event.program_days.all()), [first_day, last_day])
        self.assertEqual(first_day.event, event)

    def test_event_day_rejects_date_outside_event_range(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Festival corto",
            start_date=date.today() + timedelta(days=2),
            end_date=date.today() + timedelta(days=3),
        )
        day = EventDay(event=event, date=event.end_date + timedelta(days=1))

        with self.assertRaises(ValidationError):
            day.full_clean()

    def test_program_item_belongs_to_day_and_orders_chronologically(self):
        event = Event.objects.create(
            destination=self.destination,
            title="Festival con agenda",
            start_date=date.today() + timedelta(days=2),
        )
        day = EventDay.objects.create(event=event, date=event.start_date)
        late = EventProgramItem.objects.create(
            event_day=day, title="Concierto", start_time="20:00", order=1
        )
        early = EventProgramItem.objects.create(
            event_day=day, title="Apertura", start_time="09:00", order=2
        )

        self.assertEqual(list(day.program_items.all()), [early, late])
        self.assertEqual(early.event_day, day)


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
            subtitle="Colombia se encuentra en Villanueva.",
            short_intro="Una guía breve para planear el viaje gastronómico.",
            short_description="Sabores ficticios del llano.",
            description="Evento ficticio para probar busqueda por gastronomia.",
            start_date=date.today() + timedelta(days=20),
            end_date=date.today() + timedelta(days=22),
            location_name="Plazoleta ficticia",
            category=Event.Category.GASTRONOMY,
            organizer_name="Organización de prueba",
            website_url="https://example.com/oficial",
            is_free=True,
            recommended_for="Familias",
            practical_info="Lleva hidratación.",
            source_name="Fuente oficial de prueba",
            source_url="https://example.com/fuente",
            last_verified_at=timezone.now(),
            verification_status=Event.VerificationStatus.VERIFIED,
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
        self.food_category = Category.objects.create(
            name="Restaurantes", slug="restaurantes", is_active=True
        )
        self.lodging_category = Category.objects.create(
            name="Hoteles", slug="hoteles", is_active=True
        )
        self.tourism_category = Category.objects.create(
            name="Turismo", slug="turismo", is_active=True
        )
        self.food_place = Place.objects.create(
            destination=self.destination,
            category=self.food_category,
            name="Restaurante del destino",
            slug="restaurante-del-destino",
            is_active=True,
        )
        self.lodging_place = Place.objects.create(
            destination=self.destination,
            category=self.lodging_category,
            name="Hotel del destino",
            slug="hotel-del-destino",
            is_active=True,
        )
        self.other_destination_place = Place.objects.create(
            destination=self.other_destination,
            category=self.food_category,
            name="Restaurante de otro destino",
            slug="restaurante-otro-destino",
            is_active=True,
        )
        self.route = Route.objects.create(
            destination=self.destination,
            title="Ruta cultural de prueba",
            slug="ruta-cultural-de-prueba",
            is_active=True,
        )
        self.experience = Experience.objects.create(
            destination=self.destination,
            title="Experiencia local de prueba",
            slug="experiencia-local-de-prueba",
            is_active=True,
        )
        self.program_day = EventDay.objects.create(
            event=self.future_event,
            date=self.future_event.start_date,
            title="Viernes de apertura",
            is_active=True,
        )
        self.program_item = EventProgramItem.objects.create(
            event_day=self.program_day,
            title="Concierto principal",
            start_time="20:00",
            venue_name="Tarima principal",
            category=EventProgramItem.Category.MUSIC,
            is_active=True,
        )
        EventProgramItem.objects.create(
            event_day=self.program_day,
            title="Actividad interna inactiva",
            start_time="21:00",
            is_active=False,
        )
        inactive_day = EventDay.objects.create(
            event=self.future_event,
            date=self.future_event.start_date + timedelta(days=1),
            title="Día oculto",
            is_active=False,
        )
        EventProgramItem.objects.create(
            event_day=inactive_day,
            title="Actividad de día inactivo",
            start_time="10:00",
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
        self.assertTrue(schema["isAccessibleForFree"])
        self.assertEqual(schema["organizer"]["name"], "Organización de prueba")

    def test_event_detail_renders_superlanding_hero_and_program(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, 'id="event-title"')
        self.assertContains(response, "Colombia se encuentra en Villanueva.")
        self.assertContains(response, "Programación")
        self.assertContains(response, "Viernes de apertura")
        self.assertContains(response, "Concierto principal")
        self.assertContains(response, "Tarima principal")

    def test_event_detail_hides_inactive_days_and_program_items(self):
        response = self.client.get(self.get_detail_url())

        self.assertNotContains(response, "Actividad interna inactiva")
        self.assertNotContains(response, "Día oculto")
        self.assertNotContains(response, "Actividad de día inactivo")

    def test_event_detail_shows_upcoming_temporal_status(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Próximamente")

    def test_temporal_statuses_cover_today_ongoing_and_finished(self):
        today_event = Event.objects.create(
            destination=self.destination,
            title="Evento de hoy",
            start_date=date.today(),
        )
        ongoing_event = Event.objects.create(
            destination=self.destination,
            title="Evento en curso",
            start_date=date.today() - timedelta(days=1),
            end_date=date.today() + timedelta(days=1),
        )

        self.assertEqual(today_event.get_temporal_status(), "today")
        self.assertEqual(ongoing_event.get_temporal_status(), "ongoing")
        self.assertEqual(self.past_event.get_temporal_status(), "finished")

    def test_verified_badge_only_appears_for_verified_event(self):
        verified_response = self.client.get(self.get_detail_url())
        draft_response = self.client.get(self.get_detail_url(self.culture_event))

        self.assertContains(verified_response, "✓ Información verificada")
        self.assertNotContains(draft_response, "✓ Información verificada")
        self.assertContains(draft_response, "Información pendiente de verificación editorial.")

    def test_event_detail_shows_source(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Fuente oficial de prueba")
        self.assertContains(response, "Consultar fuente")

    def test_event_detail_only_recommends_food_from_same_destination(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Restaurante del destino")
        self.assertNotContains(response, "Restaurante de otro destino")

    def test_event_detail_recommends_lodging_routes_and_experiences(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Hotel del destino")
        self.assertContains(response, "Ruta cultural de prueba")
        self.assertContains(response, "Experiencia local de prueba")

    def test_meta_description_prefers_short_intro(self):
        response = self.client.get(self.get_detail_url())

        self.assertEqual(
            response.context["seo_description"],
            "Una guía breve para planear el viaje gastronómico.",
        )
        self.assertIn("Programación | Ítaca", response.context["seo_title"])

    def test_finished_event_has_honest_ux_and_completed_schema(self):
        response = self.client.get(self.get_detail_url(self.past_event))
        schema = _extract_json_ld(response)

        self.assertContains(response, "Este evento ya finalizó.")
        self.assertContains(response, "Descubre próximos eventos")
        self.assertEqual(schema["eventStatus"], "https://schema.org/EventCompleted")


class EventSeedTests(TestCase):
    def test_seed_can_run_twice_without_duplicate_program(self):
        call_command("seed_itaca_base")
        call_command("seed_itaca_base")

        event = Event.objects.get(slug="festival-local-de-sabores-llaneros")
        self.assertEqual(event.program_days.count(), 3)
        self.assertEqual(
            EventProgramItem.objects.filter(event_day__event=event).count(),
            10,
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
