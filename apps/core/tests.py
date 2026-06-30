import json
import re
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.events.models import Event
from apps.experiences.models import Experience
from apps.places.models import Place, PlaceExternalReviewSource, PlaceHighlight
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

    def test_home_includes_seo_metadata_and_json_ld(self):
        response = self.client.get(reverse("core:home"))
        html = response.content.decode()
        schema = _extract_json_ld(response)

        self.assertIn("<title>Ítaca — El viaje empieza aquí</title>", html)
        self.assertIn('name="description"', html)
        self.assertIn('<link rel="canonical" href="http://testserver/">', html)
        self.assertIn('property="og:title"', html)
        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "WebSite")


class HealthcheckTests(TestCase):
    def test_healthz_returns_200(self):
        response = self.client.get(reverse("core:healthz"))

        self.assertEqual(response.status_code, 200)

    def test_healthz_returns_safe_json(self):
        response = self.client.get(reverse("core:healthz"))

        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json(), {"status": "ok"})

    def test_public_operational_routes_still_respond(self):
        for url in ("/", "/sitemap.xml", "/robots.txt"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)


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

    def test_seed_creates_landing_data_without_duplicate_highlights(self):
        self.run_seed()
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")
        cafe = Place.objects.get(destination=destination, slug="sabana-cafe-local")
        restaurant = Place.objects.get(
            destination=destination,
            slug="restaurante-sabor-de-itaca",
        )

        self.assertEqual(cafe.landing_headline, "Café y encuentros con sabor de sabana")
        self.assertEqual(cafe.main_cta_type, Place.MainCtaType.WHATSAPP)
        self.assertEqual(restaurant.landing_headline, "Comida llanera con sabor local")
        self.assertEqual(PlaceHighlight.objects.filter(place=cafe).count(), 3)
        self.assertEqual(PlaceHighlight.objects.filter(place=restaurant).count(), 3)

    def test_seed_creates_external_review_sources_without_duplicates(self):
        self.run_seed()
        self.run_seed()

        destination = Destination.objects.get(slug="villanueva-casanare")
        cafe = Place.objects.get(destination=destination, slug="sabana-cafe-local")
        restaurant = Place.objects.get(
            destination=destination,
            slug="restaurante-sabor-de-itaca",
        )

        self.assertEqual(PlaceExternalReviewSource.objects.filter(place=cafe).count(), 3)
        self.assertEqual(
            PlaceExternalReviewSource.objects.filter(place=restaurant).count(),
            3,
        )
        self.assertTrue(
            PlaceExternalReviewSource.objects.filter(
                place=restaurant,
                platform=PlaceExternalReviewSource.Platform.GOOGLE,
                profile_url="https://example.com/reputacion/restaurante-sabor-google",
            ).exists()
        )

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


class GooglePlacesReadinessCommandTests(TestCase):
    def test_audit_google_places_readiness_command_runs_without_api(self):
        output = StringIO()

        call_command("audit_google_places_readiness", stdout=output)

        body = output.getvalue()
        self.assertIn("Preparacion Google Places", body)
        self.assertIn("Google Places configurado: no", body)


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


class DiscoveryFilesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_itaca_base", stdout=StringIO())
        Destination.objects.create(
            name="Destino Oculto",
            department="Meta",
            is_active=False,
        )

    def test_robots_txt_returns_plain_text_with_expected_rules(self):
        response = self.client.get("/robots.txt")
        body = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/plain", response["Content-Type"])
        self.assertIn("User-agent: *", body)
        self.assertIn("Allow: /", body)
        self.assertIn("Sitemap: http://testserver/sitemap.xml", body)
        self.assertIn("Disallow: /admin/", body)
        self.assertIn("Disallow: /django-admin/", body)
        self.assertIn("Disallow: /destinos/*/mapa/puntos/", body)
        self.assertIn("Disallow: /destinos/*/lugares/*/contacto/", body)
        self.assertIn("Disallow: /destinos/*/lugares/*/qr/", body)
        self.assertIn("Disallow: /destinos/*/lugares/*/promocion/", body)
        self.assertNotIn("Disallow: /registrar-negocio/", body)

    def test_sitemap_xml_returns_public_indexable_urls(self):
        response = self.client.get("/sitemap.xml")
        body = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn("xml", response["Content-Type"])
        self.assertIn("<urlset", body)
        self.assertIn("<loc>http://example.com/</loc>", body)
        self.assertIn("/destinos/</loc>", body)
        self.assertIn("/registrar-negocio/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/lugares/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/mapa/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/eventos/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/rutas/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/experiencias/</loc>", body)
        self.assertIn("/destinos/villanueva-casanare/registrar-negocio/</loc>", body)
        self.assertIn(
            "/destinos/villanueva-casanare/lugares/sabana-cafe-local/</loc>",
            body,
        )
        self.assertIn(
            "/destinos/villanueva-casanare/eventos/festival-local-de-sabores-llaneros/</loc>",
            body,
        )
        self.assertIn(
            "/destinos/villanueva-casanare/rutas/plan-familiar-de-un-dia-en-villanueva/</loc>",
            body,
        )
        self.assertIn(
            "/destinos/villanueva-casanare/experiencias/experiencia-de-cacao-local/</loc>",
            body,
        )

    def test_sitemap_xml_excludes_internal_tracking_admin_and_inactive_urls(self):
        response = self.client.get("/sitemap.xml")
        body = response.content.decode()

        self.assertNotIn("/mapa/puntos/", body)
        self.assertNotIn("/contacto/", body)
        self.assertNotIn("/qr/", body)
        self.assertNotIn("/promocion/", body)
        self.assertNotIn("/admin/", body)
        self.assertNotIn("/django-admin/", body)
        self.assertNotIn("/registrar-negocio/gracias/", body)
        self.assertNotIn("/destinos/destino-oculto-meta/", body)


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
