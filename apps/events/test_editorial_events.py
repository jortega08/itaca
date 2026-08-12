import json
import tempfile
from datetime import date, datetime
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django.db import IntegrityError, transaction
from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.destinations.models import Destination

from .models import Event, EventDay, EventProgramItem, EventProgramPoint, EventSource


class EventSourceTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Destino editorial", department="Casanare", region="orinoquia"
        )
        self.event = Event.objects.create(
            destination=self.destination,
            title="Evento editorial",
            start_date=date(2026, 8, 15),
        )

    def test_source_belongs_to_event_and_multiple_sources_are_allowed(self):
        first = EventSource.objects.create(
            event=self.event,
            title="Fuente general",
            publisher="Alcaldía",
            url="https://example.com/general",
            is_official=True,
        )
        EventSource.objects.create(
            event=self.event,
            title="Fuente de agenda",
            publisher="Instituto",
            url="https://example.com/agenda",
            scope=EventSource.Scope.SCHEDULE,
        )

        self.assertEqual(first.event, self.event)
        self.assertEqual(self.event.sources.count(), 2)

    def test_source_rejects_invalid_url(self):
        source = EventSource(
            event=self.event,
            title="Fuente inválida",
            publisher="Editor",
            url="no-es-url",
        )

        with self.assertRaises(ValidationError):
            source.full_clean()

    def test_same_url_is_unique_per_event(self):
        EventSource.objects.create(
            event=self.event,
            title="Fuente",
            publisher="Editor",
            url="https://example.com/fuente",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                EventSource.objects.create(
                    event=self.event,
                    title="Fuente repetida",
                    publisher="Editor",
                    url="https://example.com/fuente",
                )

    def test_official_source_does_not_verify_event_automatically(self):
        EventSource.objects.create(
            event=self.event,
            title="Fuente oficial",
            publisher="Alcaldía",
            url="https://example.com/oficial",
            is_official=True,
        )
        self.event.refresh_from_db()

        self.assertEqual(self.event.verification_status, Event.VerificationStatus.DRAFT)


class EditorialImporterTests(TestCase):
    def _payload(self, **event_overrides):
        event = {
            "slug": "evento-real",
            "title": "Evento real",
            "start_date": "2026-08-15",
            "end_date": "2026-08-16",
            "verification_status": "needs_review",
            "program_status": "partial",
        }
        event.update(event_overrides)
        return {
            "schema_version": 1,
            "batch": "prueba",
            "events": [
                {
                    "destination": {
                        "slug": "destino-real",
                        "name": "Destino Real",
                        "department": "Casanare",
                        "region": "orinoquia",
                    },
                    "event": event,
                    "sources": [
                        {
                            "title": "Fuente",
                            "publisher": "Medio",
                            "url": "https://example.com/fuente",
                            "source_type": "media",
                            "scope": "general",
                            "is_official": False,
                        }
                    ],
                    "days": [
                        {
                            "date": "2026-08-15",
                            "title": "Sábado",
                            "items": [
                                {
                                    "title": "Actividad confirmada",
                                    "start_time": "09:00",
                                    "venue_name": "Plaza",
                                    "category": "cultural",
                                }
                            ],
                        }
                    ],
                }
            ],
        }

    def _run(self, payload, *args):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            output = StringIO()
            call_command("import_editorial_events", path, *args, stdout=output)
            return output.getvalue()

    def test_valid_json_creates_event_day_item_and_source(self):
        self._run(self._payload())

        event = Event.objects.get(slug="evento-real")
        self.assertEqual(event.program_status, Event.ProgramStatus.PARTIAL)
        self.assertEqual(EventDay.objects.filter(event=event).count(), 1)
        self.assertEqual(EventProgramItem.objects.filter(event_day__event=event).count(), 1)
        self.assertEqual(EventSource.objects.filter(event=event).count(), 1)

    def test_dry_run_does_not_write(self):
        output = self._run(self._payload(), "--dry-run")

        self.assertFalse(Event.objects.exists())
        self.assertIn("DRY RUN", output)

    def test_second_import_does_not_duplicate_related_records(self):
        payload = self._payload()
        self._run(payload)
        self._run(payload)

        self.assertEqual(Event.objects.count(), 1)
        self.assertEqual(EventSource.objects.count(), 1)
        self.assertEqual(EventDay.objects.count(), 1)
        self.assertEqual(EventProgramItem.objects.count(), 1)

    def test_updates_supplied_fields_without_erasing_omitted_manual_fields(self):
        self._run(self._payload(description="Descripción editorial"))
        event = Event.objects.get(slug="evento-real")
        event.practical_info = "Nota manual que debe conservarse"
        event.save()

        self._run(self._payload(title="Evento actualizado"))
        event.refresh_from_db()

        self.assertEqual(event.title, "Evento actualizado")
        self.assertEqual(event.practical_info, "Nota manual que debe conservarse")

    def test_schedule_time_change_updates_unique_title_and_venue(self):
        payload = self._payload()
        self._run(payload)
        payload["events"][0]["days"][0]["items"][0]["start_time"] = "10:30"
        self._run(payload)

        self.assertEqual(EventProgramItem.objects.count(), 1)
        self.assertEqual(EventProgramItem.objects.get().start_time.strftime("%H:%M"), "10:30")

    def test_replace_program_false_preserves_existing_item(self):
        payload = self._payload()
        self._run(payload)
        day = EventDay.objects.get()
        EventProgramItem.objects.create(event_day=day, title="Actividad manual")
        self._run(payload)

        self.assertTrue(EventProgramItem.objects.filter(title="Actividad manual").exists())

    def test_replace_program_true_removes_items_not_in_file(self):
        payload = self._payload()
        self._run(payload)
        day = EventDay.objects.get()
        EventProgramItem.objects.create(event_day=day, title="Actividad obsoleta")
        payload["events"][0]["replace_program"] = True
        self._run(payload)

        self.assertFalse(EventProgramItem.objects.filter(title="Actividad obsoleta").exists())
        self.assertTrue(EventProgramItem.objects.filter(title="Actividad confirmada").exists())

    def test_rejects_invalid_dates(self):
        payload = self._payload(end_date="2026-08-14")

        with self.assertRaises(CommandError):
            self._run(payload)

    def test_rejects_event_without_source(self):
        payload = self._payload()
        payload["events"][0]["sources"] = []

        with self.assertRaises(CommandError):
            self._run(payload)

    def test_imports_activity_landing_distance_and_valid_geojson(self):
        payload = self._payload()
        item = payload["events"][0]["days"][0]["items"][0]
        item.update(
            {
                "slug": "actividad-confirmada",
                "has_detail_page": True,
                "route_distance_km": 2.75,
                "route_summary": "Salida → llegada",
                "route_geometry": {
                    "type": "LineString",
                    "coordinates": [[-72.1, 4.1], [-72.2, 4.2]],
                },
                "start_location": {
                    "type": "Point",
                    "coordinates": [-72.1, 4.1],
                },
                "end_location": {
                    "type": "Point",
                    "coordinates": [-72.2, 4.2],
                },
            }
        )

        self._run(payload)
        imported = EventProgramItem.objects.get(slug="actividad-confirmada")

        self.assertTrue(imported.has_detail_page)
        self.assertEqual(str(imported.route_distance_km), "2.75")
        self.assertEqual(imported.route_summary, "Salida → llegada")
        self.assertEqual(imported.route_geometry.geom_type, "LineString")
        self.assertEqual(imported.route_geometry.srid, 4326)
        self.assertEqual(imported.start_location.geom_type, "Point")
        self.assertEqual(imported.end_location.geom_type, "Point")

    def test_rejects_invalid_route_geojson(self):
        payload = self._payload()
        payload["events"][0]["days"][0]["items"][0]["route_geometry"] = {
            "type": "Point",
            "coordinates": [-72.1, 4.1],
        }

        with self.assertRaisesMessage(CommandError, "debe ser GeoJSON LineString"):
            self._run(payload)

    def test_reimport_does_not_duplicate_points_and_removes_stale_points(self):
        payload = self._payload()
        item = payload["events"][0]["days"][0]["items"][0]
        item["points"] = [
            {
                "name": "Punto de salud",
                "point_type": "health",
                "description": "Atención básica",
                "location": {
                    "type": "Point",
                    "coordinates": [-72.15, 4.15],
                },
                "order": 10,
            }
        ]

        self._run(payload)
        self._run(payload)
        self.assertEqual(EventProgramPoint.objects.count(), 1)

        item["points"] = []
        self._run(payload)
        self.assertEqual(EventProgramPoint.objects.count(), 0)


class TemporaryMediaMixin:
    @classmethod
    def setUpClass(cls):
        cls._media_directory = tempfile.TemporaryDirectory()
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_directory.name)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        cls._media_directory.cleanup()


class RealEditorialBatchTests(TemporaryMediaMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.path = Path(settings.BASE_DIR) / "data/editorial/events/2026-08-colombia-fiestas.json"
        call_command("import_editorial_events", cls.path, stdout=StringIO())

    def test_four_real_events_are_importable_with_expected_verification(self):
        expected = {
            "festival-nacional-de-colonias-2026": Event.VerificationStatus.NEEDS_REVIEW,
            "fiesta-del-maiz-2026": Event.VerificationStatus.VERIFIED,
            "festival-nacional-del-pasillo-colombiano-2026": Event.VerificationStatus.VERIFIED,
            "festival-fortaleza-rock-2026": Event.VerificationStatus.VERIFIED,
        }
        self.assertEqual(Event.objects.count(), 4)
        for slug, status in expected.items():
            self.assertEqual(Event.objects.get(slug=slug).verification_status, status)

    def test_fortaleza_creates_complete_two_day_schedule(self):
        fortaleza = Event.objects.get(slug="festival-fortaleza-rock-2026")

        self.assertEqual(fortaleza.program_status, Event.ProgramStatus.COMPLETE)
        self.assertEqual(fortaleza.program_days.count(), 2)
        self.assertEqual(
            EventProgramItem.objects.filter(event_day__event=fortaleza).count(), 20
        )
        self.assertTrue(
            EventProgramItem.objects.filter(
                event_day__event=fortaleza, title="1280 Almas", start_time="21:30"
            ).exists()
        )

    def test_colonias_has_complete_four_day_program(self):
        colonias = Event.objects.get(slug="festival-nacional-de-colonias-2026")

        self.assertEqual(colonias.program_status, Event.ProgramStatus.COMPLETE)
        self.assertEqual(colonias.program_days.count(), 4)
        self.assertEqual(
            EventProgramItem.objects.filter(event_day__event=colonias).count(), 15
        )

    def test_colonias_imports_distinct_cover_and_hero_images(self):
        colonias = Event.objects.get(slug="festival-nacional-de-colonias-2026")

        self.assertIn("/cover-", colonias.cover_image.name)
        self.assertIn("/hero-", colonias.hero_image.name)
        self.assertNotEqual(colonias.cover_image.name, colonias.hero_image.name)

    def test_colonias_routes_and_featured_activities_are_structured(self):
        colonias = Event.objects.get(slug="festival-nacional-de-colonias-2026")
        items = EventProgramItem.objects.filter(event_day__event=colonias)

        self.assertEqual(items.exclude(route_summary="").count(), 5)
        for title in (
            "Cabalgata Femenina",
            "Desfile Institucional de Trajes Típicos y de Comerciantes",
            "Desfile de Carrozas",
            "Gran Cabalgata General",
            "Cabalgata de Caballos Inflables y Botargas",
            "Apertura oficial del festival + Noche de Silvestre Dangond",
            "Noche de Eddy Herrera",
        ):
            self.assertTrue(items.filter(title=title, is_featured=True).exists())

    def test_colonias_five_routes_have_landings_without_fictitious_geometry(self):
        colonias = Event.objects.get(slug="festival-nacional-de-colonias-2026")
        routes = EventProgramItem.objects.filter(
            event_day__event=colonias,
            has_detail_page=True,
        )

        self.assertEqual(routes.count(), 5)
        self.assertFalse(routes.filter(route_geometry__isnull=False).exists())
        self.assertFalse(routes.filter(start_location__isnull=False).exists())
        self.assertFalse(routes.filter(end_location__isnull=False).exists())
        self.assertFalse(EventProgramPoint.objects.filter(program_item__in=routes).exists())

        feminine = routes.get(slug="cabalgata-femenina")
        self.assertEqual(str(feminine.route_distance_km), "6.20")
        self.assertIn("Calle 7 hasta Bomberos", feminine.route_summary)
        self.assertIn("bebederos", feminine.route_notes)

    def test_colonias_import_remains_idempotent(self):
        colonias = Event.objects.get(slug="festival-nacional-de-colonias-2026")
        original_images = (colonias.cover_image.name, colonias.hero_image.name)
        call_command("import_editorial_events", self.path, stdout=StringIO())
        colonias.refresh_from_db()

        self.assertEqual(colonias.program_days.count(), 4)
        self.assertEqual(
            EventProgramItem.objects.filter(event_day__event=colonias).count(), 15
        )
        self.assertEqual(
            (colonias.cover_image.name, colonias.hero_image.name), original_images
        )


class ColoniasLandingTests(TemporaryMediaMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        path = Path(settings.BASE_DIR) / "data/editorial/events/2026-08-colombia-fiestas.json"
        call_command("import_editorial_events", path, stdout=StringIO())
        cls.event = Event.objects.get(slug="festival-nacional-de-colonias-2026")
        cls.url = reverse(
            "events:event_detail",
            kwargs={
                "destination_slug": cls.event.destination.slug,
                "event_slug": cls.event.slug,
            },
        )

    def test_landing_renders_day_selector_highlights_routes_artists_and_note(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jue 13")
        self.assertContains(response, "Vie 14")
        self.assertContains(response, "Sáb 15")
        self.assertContains(response, "Dom 16")
        self.assertContains(response, "Actividades que marcan la agenda")
        self.assertContains(response, "Recorridos, desfiles y cabalgatas")
        self.assertContains(response, "Artistas y noches principales")
        self.assertContains(response, "Concentración y alistamiento desde el mediodía")
        self.assertContains(response, "Silvestre Dangond")
        self.assertContains(response, "Eddy Herrera")
        self.assertContains(response, self.event.hero_image.url)

    def test_event_card_prioritizes_official_poster_over_landscape(self):
        html = render_to_string(
            "events/partials/event_card.html",
            {"event": self.event, "destination": self.event.destination},
        )

        self.assertIn(self.event.cover_image.url, html)
        self.assertNotIn(self.event.hero_image.url, html)
        self.assertIn("Póster oficial", html)

    def test_day_selector_uses_requested_day(self):
        response = self.client.get(self.url, {"dia": "2026-08-16"})

        self.assertEqual(response.context["selected_program_day"].date, date(2026, 8, 16))
        self.assertContains(response, 'aria-current="date"')
        self.assertContains(response, "Domingo 16 · Cabalgatas y cierre musical")

    @patch("apps.events.views.timezone.localdate", return_value=date(2026, 8, 14))
    @patch(
        "apps.events.views.timezone.localtime",
        return_value=timezone.make_aware(datetime(2026, 8, 14, 19, 0)),
    )
    def test_today_now_and_next_are_classified_dynamically(
        self, _mocked_localtime, _mocked_localdate
    ):
        response = self.client.get(self.url)
        sections = response.context["today_sections"]

        self.assertContains(response, "Lo que pasa hoy")
        self.assertIn("Tarima Principal · Muestra cultural", [item.title for item in sections["now"]])
        self.assertIn("Noche principal del viernes", [item.title for item in sections["soon"]])
        self.assertIn("Cultura Rodante", [item.title for item in sections["finished"]])
        self.assertIn(
            "Desfile Institucional de Trajes Típicos y de Comerciantes",
            [item.title for item in sections["started"]],
        )
        self.assertEqual(response.context["selected_program_day"].date, date(2026, 8, 14))

    def test_landing_tolerates_missing_optional_route_and_artist_fields(self):
        event = Event.objects.create(
            destination=self.event.destination,
            title="Evento mínimo",
            slug="evento-minimo",
            start_date=date(2026, 9, 1),
        )
        day = EventDay.objects.create(event=event, date=event.start_date)
        EventProgramItem.objects.create(event_day=day, title="Actividad sin extras")
        url = reverse(
            "events:event_detail",
            kwargs={"destination_slug": event.destination.slug, "event_slug": event.slug},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Actividad sin extras")

    @patch("apps.core.views.timezone.localdate", return_value=date(2026, 8, 12))
    def test_home_classifies_real_events_automatically(self, _mocked_date):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "36.º Festival Nacional de Colonias")
        self.assertContains(response, "XV Festival Fortaleza Rock")
