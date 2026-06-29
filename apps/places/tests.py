import json
import re
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination

from .models import Category, Place, PlaceContactClick, Service


class PlaceModelTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
        )
        self.category = Category.objects.create(name="Restaurantes")

    def test_creates_place_for_destination(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Restaurante Sabor de Itaca",
        )

        self.assertEqual(place.destination, self.destination)
        self.assertEqual(str(place), "Restaurante Sabor de Itaca — Villanueva")

    def test_place_slug_is_unique_per_destination(self):
        Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Sabana Cafe Local",
            slug="sabana-cafe-local",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Place.objects.create(
                    destination=self.destination,
                    category=self.category,
                    name="Otro lugar",
                    slug="sabana-cafe-local",
                )

    def test_builds_whatsapp_url(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Sabana Cafe Local",
            whatsapp_number="+57 (300) 123-4567",
        )

        self.assertEqual(place.get_whatsapp_url(), "https://wa.me/573001234567")

    def test_builds_google_maps_url_from_coordinates(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Mirador de prueba",
            latitude=Decimal("5.283333"),
            longitude=Decimal("-72.800000"),
        )

        self.assertEqual(
            place.get_google_maps_url(),
            "https://www.google.com/maps?q=5.283333,-72.800000",
        )


class PlaceListViewTests(TestCase):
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
        self.restaurant_category = Category.objects.create(
            name="Restaurantes",
            slug="restaurantes",
            is_active=True,
        )
        self.hotel_category = Category.objects.create(
            name="Hoteles",
            slug="hoteles",
            is_active=True,
        )
        self.wifi_service = Service.objects.create(
            name="Wi-Fi",
            slug="wi-fi",
            is_active=True,
        )
        self.pool_service = Service.objects.create(
            name="Piscina",
            slug="piscina",
            is_active=True,
        )
        self.featured_place = Place.objects.create(
            destination=self.destination,
            category=self.restaurant_category,
            name="Sabana Cafe Local",
            short_description="Cafe de prueba con cacao local.",
            description="Un lugar ficticio para probar busqueda por texto.",
            address="Calle ficticia 1",
            neighborhood_or_sector="Centro",
            whatsapp_number="+57 (300) 123-4567",
            latitude=Decimal("5.283333"),
            longitude=Decimal("-72.800000"),
            is_featured=True,
            is_verified=True,
            is_active=True,
        )
        self.featured_place.services.add(self.wifi_service)
        self.hotel_place = Place.objects.create(
            destination=self.destination,
            category=self.hotel_category,
            name="Hotel Camino del Llano",
            short_description="Hotel ficticio con piscina.",
            is_featured=False,
            is_verified=False,
            is_active=True,
        )
        self.hotel_place.services.add(self.pool_service)
        self.inactive_place = Place.objects.create(
            destination=self.destination,
            category=self.restaurant_category,
            name="Lugar Inactivo",
            latitude=Decimal("5.290000"),
            longitude=Decimal("-72.810000"),
            is_active=False,
        )
        self.other_destination_place = Place.objects.create(
            destination=self.other_destination,
            category=self.restaurant_category,
            name="Lugar de Otro Destino",
            latitude=Decimal("5.330000"),
            longitude=Decimal("-72.390000"),
            is_active=True,
        )

    def get_url(self, destination=None):
        destination = destination or self.destination
        return reverse("places:place_list", kwargs={"destination_slug": destination.slug})

    def get_detail_url(self, place=None, destination=None):
        place = place or self.featured_place
        destination = destination or place.destination
        return reverse(
            "places:place_detail",
            kwargs={
                "destination_slug": destination.slug,
                "place_slug": place.slug,
            },
        )

    def get_contact_url(self, click_type, place=None, destination=None):
        place = place or self.featured_place
        destination = destination or place.destination
        return reverse(
            "places:place_contact_redirect",
            kwargs={
                "destination_slug": destination.slug,
                "place_slug": place.slug,
                "click_type": click_type,
            },
        )

    def get_map_url(self, destination=None):
        destination = destination or self.destination
        return reverse("places:place_map", kwargs={"destination_slug": destination.slug})

    def get_map_points_url(self, destination=None):
        destination = destination or self.destination
        return reverse(
            "places:place_map_points",
            kwargs={"destination_slug": destination.slug},
        )

    def test_place_list_returns_200_for_active_destination(self):
        response = self.client.get(self.get_url())

        self.assertEqual(response.status_code, 200)

    def test_place_list_returns_404_for_inactive_destination(self):
        response = self.client.get(self.get_url(self.inactive_destination))

        self.assertEqual(response.status_code, 404)

    def test_place_list_shows_only_active_places_for_current_destination(self):
        response = self.client.get(self.get_url())

        self.assertContains(response, "Sabana Cafe Local")
        self.assertContains(response, "Hotel Camino del Llano")
        self.assertNotContains(response, "Lugar Inactivo")
        self.assertNotContains(response, "Lugar de Otro Destino")

    def test_text_filter_works(self):
        response = self.client.get(self.get_url(), {"q": "cacao"})

        self.assertContains(response, "Sabana Cafe Local")
        self.assertNotContains(response, "Hotel Camino del Llano")

    def test_category_filter_works(self):
        response = self.client.get(self.get_url(), {"category": "hoteles"})

        self.assertContains(response, "Hotel Camino del Llano")
        self.assertNotContains(response, "Sabana Cafe Local")

    def test_service_filter_works(self):
        response = self.client.get(self.get_url(), {"service": "wi-fi"})

        self.assertContains(response, "Sabana Cafe Local")
        self.assertNotContains(response, "Hotel Camino del Llano")

    def test_featured_filter_works(self):
        response = self.client.get(self.get_url(), {"featured": "1"})

        self.assertContains(response, "Sabana Cafe Local")
        self.assertNotContains(response, "Hotel Camino del Llano")

    def test_verified_filter_works(self):
        response = self.client.get(self.get_url(), {"verified": "1"})

        self.assertContains(response, "Sabana Cafe Local")
        self.assertNotContains(response, "Hotel Camino del Llano")

    def test_htmx_request_returns_results_partial(self):
        response = self.client.get(
            self.get_url(),
            {"q": "cacao"},
            HTTP_HX_REQUEST="true",
        )

        self.assertContains(response, 'id="place-results"')
        self.assertContains(response, "Sabana Cafe Local")
        self.assertNotContains(response, "Lugares para descubrir en Villanueva")

    def test_place_list_includes_tracked_whatsapp_and_google_maps_links(self):
        response = self.client.get(self.get_url())

        self.assertContains(
            response,
            self.get_contact_url("whatsapp"),
        )
        self.assertContains(
            response,
            self.get_contact_url("map"),
        )
        self.assertContains(response, self.featured_place.get_absolute_url())

    def test_place_get_absolute_url_returns_destination_scoped_detail_url(self):
        self.assertEqual(
            self.featured_place.get_absolute_url(),
            "/destinos/villanueva-casanare/lugares/sabana-cafe-local/",
        )

    def test_place_detail_returns_200_for_active_place_in_active_destination(self):
        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)

    def test_place_detail_returns_404_for_inactive_destination(self):
        response = self.client.get(
            self.get_detail_url(place=self.featured_place, destination=self.inactive_destination)
        )

        self.assertEqual(response.status_code, 404)

    def test_place_detail_returns_404_for_inactive_place(self):
        response = self.client.get(self.get_detail_url(self.inactive_place))

        self.assertEqual(response.status_code, 404)

    def test_place_detail_returns_404_for_place_from_another_destination(self):
        response = self.client.get(
            self.get_detail_url(place=self.other_destination_place, destination=self.destination)
        )

        self.assertEqual(response.status_code, 404)

    def test_place_detail_shows_place_information_and_services(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Sabana Cafe Local")
        self.assertContains(response, "Restaurantes")
        self.assertContains(response, "Villanueva")
        self.assertContains(response, "Cafe de prueba con cacao local.")
        self.assertContains(response, "Wi-Fi")

    def test_place_detail_includes_local_business_schema(self):
        response = self.client.get(self.get_detail_url())
        html = response.content.decode()
        schema = _extract_json_ld(response)

        self.assertIn(
            f'<link rel="canonical" href="http://testserver{self.featured_place.get_absolute_url()}">',
            html,
        )
        self.assertIn('property="og:title"', html)
        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "LocalBusiness")
        self.assertEqual(schema["name"], "Sabana Cafe Local")
        self.assertEqual(schema["geo"]["longitude"], -72.8)

    def test_place_detail_shows_tracked_contact_links(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, self.get_contact_url("whatsapp"))
        self.assertContains(response, self.get_contact_url("map"))

    def test_contact_redirect_registers_click_and_redirects_to_whatsapp(self):
        response = self.client.get(
            self.get_contact_url("whatsapp"),
            REMOTE_ADDR="203.0.113.10",
            HTTP_USER_AGENT="Itaca tests",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "https://wa.me/573001234567")

        click = PlaceContactClick.objects.get(
            place=self.featured_place,
            click_type=PlaceContactClick.ClickType.WHATSAPP,
        )
        self.assertEqual(click.destination, self.destination)
        self.assertEqual(click.ip_address, "203.0.113.10")
        self.assertEqual(click.user_agent, "Itaca tests")

    def test_contact_redirect_redirects_to_google_maps(self):
        response = self.client.get(self.get_contact_url("map"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response["Location"],
            "https://www.google.com/maps?q=5.283333,-72.800000",
        )
        self.assertTrue(
            PlaceContactClick.objects.filter(
                place=self.featured_place,
                click_type=PlaceContactClick.ClickType.MAP,
            ).exists()
        )

    def test_contact_redirect_returns_404_for_invalid_click_type(self):
        response = self.client.get(self.get_contact_url("email"))

        self.assertEqual(response.status_code, 404)

    def test_contact_redirect_returns_404_when_required_data_is_missing(self):
        place_without_whatsapp = Place.objects.create(
            destination=self.destination,
            category=self.restaurant_category,
            name="Lugar sin WhatsApp",
            is_active=True,
        )

        response = self.client.get(
            self.get_contact_url("whatsapp", place=place_without_whatsapp)
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(
            PlaceContactClick.objects.filter(place=place_without_whatsapp).exists()
        )

    def test_place_map_returns_200_for_active_destination(self):
        response = self.client.get(self.get_map_url())

        self.assertEqual(response.status_code, 200)

    def test_place_map_returns_404_for_inactive_destination(self):
        response = self.client.get(self.get_map_url(self.inactive_destination))

        self.assertEqual(response.status_code, 404)

    def test_place_map_points_returns_valid_json(self):
        response = self.client.get(self.get_map_points_url())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertIsInstance(response.json(), list)

    def test_place_map_points_include_active_places_with_coordinates(self):
        response = self.client.get(self.get_map_points_url())
        data = response.json()
        point = data[0]

        self.assertEqual(len(data), 1)
        self.assertEqual(point["name"], "Sabana Cafe Local")
        self.assertEqual(point["category"], "Restaurantes")
        self.assertEqual(point["latitude"], 5.283333)
        self.assertEqual(point["longitude"], -72.8)
        self.assertEqual(point["detail_url"], self.featured_place.get_absolute_url())
        self.assertEqual(point["map_url"], self.get_contact_url("map"))
        self.assertEqual(point["whatsapp_url"], self.get_contact_url("whatsapp"))

    def test_place_map_points_exclude_places_without_coordinates(self):
        response = self.client.get(self.get_map_points_url())
        names = {point["name"] for point in response.json()}

        self.assertNotIn("Hotel Camino del Llano", names)

    def test_place_map_points_exclude_inactive_places(self):
        response = self.client.get(self.get_map_points_url())
        names = {point["name"] for point in response.json()}

        self.assertNotIn("Lugar Inactivo", names)

    def test_place_map_points_exclude_places_from_other_destinations(self):
        response = self.client.get(self.get_map_points_url())
        names = {point["name"] for point in response.json()}

        self.assertNotIn("Lugar de Otro Destino", names)

    def test_destination_detail_links_to_real_place_map(self):
        response = self.client.get(self.destination.get_absolute_url())

        self.assertContains(response, f'href="{self.get_map_url()}"')

    def test_place_map_includes_points_endpoint_for_javascript(self):
        response = self.client.get(self.get_map_url())

        self.assertContains(response, f'data-points-url="{self.get_map_points_url()}"')


class SeededPlaceMapEndpointTests(TestCase):
    def setUp(self):
        call_command("seed_itaca_base", stdout=StringIO())
        self.destination = Destination.objects.get(slug="villanueva-casanare")

    def get_map_points_url(self):
        return reverse(
            "places:place_map_points",
            kwargs={"destination_slug": self.destination.slug},
        )

    def test_seeded_map_points_endpoint_returns_points(self):
        response = self.client.get(self.get_map_points_url())

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.json()), 1)

    def test_seeded_map_points_have_required_fields(self):
        response = self.client.get(self.get_map_points_url())
        point = response.json()[0]

        for field in ("latitude", "longitude", "detail_url", "map_url", "category"):
            with self.subTest(field=field):
                self.assertIn(field, point)
                self.assertTrue(point[field])

    def test_seeded_map_points_belong_to_villanueva_destination(self):
        response = self.client.get(self.get_map_points_url())
        points = response.json()

        self.assertEqual(len(points), 6)
        for point in points:
            self.assertIn("/destinos/villanueva-casanare/lugares/", point["detail_url"])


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
