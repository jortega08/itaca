import json
import re
from decimal import Decimal
from io import StringIO
from urllib.parse import quote

from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.destinations.models import Destination

from .admin import update_google_external_source_from_place
from .google_places import (
    build_google_maps_place_url,
    can_sync_google_place,
    google_places_is_configured,
    normalize_google_rating,
)
from .models import (
    Category,
    Place,
    PlaceContactClick,
    PlaceExternalReviewSource,
    PlaceHighlight,
    PlaceLandingEvent,
    Service,
)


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

    def test_place_accepts_optional_landing_fields(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Cafe Landing",
            landing_headline="Café con identidad local",
            landing_subheadline="Una frase comercial de prueba.",
            landing_intro="Texto editorial de landing.",
            brand_primary_color="#2F684F",
            brand_secondary_color="#E6B85C",
            brand_accent_color="#2F80ED",
            promo_text="Promoción ficticia.",
            featured_message="Mensaje destacado ficticio.",
            main_cta_type=Place.MainCtaType.WHATSAPP,
            main_cta_label="Escribir por WhatsApp",
            menu_url="https://example.com/menu",
            video_url="https://example.com/video",
        )

        self.assertEqual(place.landing_headline, "Café con identidad local")
        self.assertEqual(place.main_cta_type, Place.MainCtaType.WHATSAPP)
        self.assertEqual(place.menu_url, "https://example.com/menu")

    def test_place_accepts_optional_google_fields(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar Google Manual",
            google_place_id="ChIJ123456",
            google_maps_url="https://www.google.com/maps/place/?q=place_id:ChIJ123456",
            google_rating=Decimal("4.50"),
            google_review_count=84,
            google_sync_enabled=True,
        )

        self.assertEqual(place.google_place_id, "ChIJ123456")
        self.assertEqual(place.google_rating, Decimal("4.50"))
        self.assertEqual(place.google_review_count, 84)
        self.assertTrue(place.google_sync_enabled)

    def test_build_google_maps_place_url_generates_expected_url(self):
        self.assertEqual(
            build_google_maps_place_url("ChIJ123456"),
            "https://www.google.com/maps/place/?q=place_id:ChIJ123456",
        )

    @override_settings(GOOGLE_PLACES_ENABLED=True, GOOGLE_PLACES_API_KEY="")
    def test_google_places_is_configured_returns_false_without_api_key(self):
        self.assertFalse(google_places_is_configured())

    @override_settings(GOOGLE_PLACES_ENABLED=False, GOOGLE_PLACES_API_KEY="test-key")
    def test_can_sync_google_place_returns_false_when_not_configured(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar pendiente de sync",
            google_place_id="ChIJ123456",
            google_sync_enabled=True,
        )

        self.assertFalse(can_sync_google_place(place))

    def test_normalize_google_rating_returns_two_decimal_rating(self):
        self.assertEqual(normalize_google_rating("4.7"), Decimal("4.70"))
        self.assertIsNone(normalize_google_rating("9.8"))

    def test_admin_action_creates_google_external_source_from_manual_data(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar con fuente Google",
            google_place_id="ChIJ123456",
            google_rating=Decimal("4.70"),
            google_review_count=120,
        )

        class DummyModelAdmin:
            message = ""

            def message_user(self, request, message):
                self.message = message

        dummy_admin = DummyModelAdmin()
        update_google_external_source_from_place(
            dummy_admin,
            None,
            Place.objects.filter(pk=place.pk),
        )

        source = PlaceExternalReviewSource.objects.get(
            place=place,
            platform=PlaceExternalReviewSource.Platform.GOOGLE,
        )
        self.assertEqual(source.external_place_id, "ChIJ123456")
        self.assertEqual(source.profile_url, build_google_maps_place_url("ChIJ123456"))
        self.assertEqual(source.rating, Decimal("4.70"))
        self.assertEqual(source.review_count, 120)
        self.assertTrue(source.is_active)
        self.assertIn("creadas/actualizadas: 1", dummy_admin.message)

    def test_place_highlight_is_created_for_place(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar con destacado",
        )
        highlight = PlaceHighlight.objects.create(
            place=place,
            title="Ambiente familiar",
            description="Destacado comercial controlado.",
        )

        self.assertEqual(highlight.place, place)
        self.assertEqual(str(highlight), "Ambiente familiar — Lugar con destacado")

    def test_place_highlights_are_ordered_by_order(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar ordenado",
        )
        PlaceHighlight.objects.create(place=place, title="Segundo", order=2)
        PlaceHighlight.objects.create(place=place, title="Primero", order=1)

        self.assertEqual(
            list(place.highlights.values_list("title", flat=True)),
            ["Primero", "Segundo"],
        )

    def test_place_external_review_source_is_created_for_place(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar con reputación",
        )
        source = PlaceExternalReviewSource.objects.create(
            place=place,
            platform=PlaceExternalReviewSource.Platform.GOOGLE,
            profile_url="https://example.com/google",
            rating=Decimal("4.60"),
            review_count=25,
            summary="Resumen editorial permitido.",
        )

        self.assertEqual(source.place, place)
        self.assertEqual(source.rating, Decimal("4.60"))
        self.assertEqual(source.review_count, 25)
        self.assertEqual(str(source), "Google Maps — Lugar con reputación")

    def test_place_external_review_source_allows_optional_metrics(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar sin métricas",
        )
        source = PlaceExternalReviewSource.objects.create(
            place=place,
            platform=PlaceExternalReviewSource.Platform.OTHER,
            profile_url="https://example.com/otro",
        )

        self.assertIsNone(source.rating)
        self.assertIsNone(source.review_count)

    def test_place_landing_event_is_created_for_place_and_destination(self):
        place = Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Lugar con analitica",
        )
        event = PlaceLandingEvent.objects.create(
            place=place,
            event_type=PlaceLandingEvent.EventType.LANDING_VIEW,
            source_path=place.get_absolute_url(),
            referrer="https://example.com",
            ip_address="203.0.113.10",
            user_agent="Itaca tests",
        )

        self.assertEqual(event.place, place)
        self.assertEqual(event.destination, self.destination)
        self.assertEqual(event.event_type, PlaceLandingEvent.EventType.LANDING_VIEW)

    def test_place_landing_event_type_choices_include_defined_types(self):
        choices = dict(PlaceLandingEvent.EventType.choices)

        for event_type in (
            PlaceLandingEvent.EventType.LANDING_VIEW,
            PlaceLandingEvent.EventType.PROMOTION_KIT_VIEW,
            PlaceLandingEvent.EventType.QR_VIEW,
            PlaceLandingEvent.EventType.COPY_LINK,
            PlaceLandingEvent.EventType.SHARE_WHATSAPP,
            PlaceLandingEvent.EventType.SHARE_FACEBOOK,
            PlaceLandingEvent.EventType.SHARE_TWITTER,
        ):
            with self.subTest(event_type=event_type):
                self.assertIn(event_type, choices)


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

    def get_qr_url(self, place=None, destination=None):
        place = place or self.featured_place
        destination = destination or place.destination
        return reverse(
            "places:place_qr",
            kwargs={
                "destination_slug": destination.slug,
                "place_slug": place.slug,
            },
        )

    def get_promotion_kit_url(self, place=None, destination=None):
        place = place or self.featured_place
        destination = destination or place.destination
        return reverse(
            "places:place_promotion_kit",
            kwargs={
                "destination_slug": destination.slug,
                "place_slug": place.slug,
            },
        )

    def get_promotion_event_url(self, place=None, destination=None):
        place = place or self.featured_place
        destination = destination or place.destination
        return reverse(
            "places:place_promotion_event",
            kwargs={
                "destination_slug": destination.slug,
                "place_slug": place.slug,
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

    def test_place_detail_tracks_landing_view(self):
        response = self.client.get(
            self.get_detail_url(),
            REMOTE_ADDR="203.0.113.20",
            HTTP_REFERER="https://example.com/origen",
            HTTP_USER_AGENT="Landing analytics test",
        )

        self.assertEqual(response.status_code, 200)
        event = PlaceLandingEvent.objects.get(
            place=self.featured_place,
            event_type=PlaceLandingEvent.EventType.LANDING_VIEW,
        )
        self.assertEqual(event.destination, self.destination)
        self.assertEqual(event.source_path, self.get_detail_url())
        self.assertEqual(event.referrer, "https://example.com/origen")
        self.assertEqual(event.ip_address, "203.0.113.20")
        self.assertEqual(event.user_agent, "Landing analytics test")

    def test_inactive_place_detail_does_not_track_landing_event(self):
        response = self.client.get(self.get_detail_url(self.inactive_place))

        self.assertEqual(response.status_code, 404)
        self.assertFalse(PlaceLandingEvent.objects.exists())

    def test_place_detail_shows_landing_headline_when_present(self):
        self.featured_place.landing_headline = "Comida llanera con sabor local"
        self.featured_place.save()

        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Comida llanera con sabor local")

    def test_place_detail_does_not_fail_without_business_logo(self):
        self.featured_place.business_logo = None
        self.featured_place.landing_headline = "Landing sin logo"
        self.featured_place.save()

        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Landing sin logo")

    def test_place_detail_shows_active_highlights_only(self):
        PlaceHighlight.objects.create(
            place=self.featured_place,
            title="Ambiente familiar",
            description="Destacado visible.",
            is_active=True,
        )
        PlaceHighlight.objects.create(
            place=self.featured_place,
            title="Destacado oculto",
            description="No debe aparecer.",
            is_active=False,
        )

        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Ambiente familiar")
        self.assertNotContains(response, "Destacado oculto")

    def test_place_detail_shows_active_external_review_sources_only(self):
        PlaceExternalReviewSource.objects.create(
            place=self.featured_place,
            platform=PlaceExternalReviewSource.Platform.GOOGLE,
            profile_url="https://example.com/google",
            rating=Decimal("4.60"),
            review_count=42,
            summary="Resumen agregado permitido.",
            is_active=True,
        )
        PlaceExternalReviewSource.objects.create(
            place=self.featured_place,
            platform=PlaceExternalReviewSource.Platform.FACEBOOK,
            profile_url="https://example.com/facebook",
            summary="Fuente inactiva.",
            is_active=False,
        )

        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Reputación en internet")
        self.assertContains(response, "Google Maps")
        self.assertContains(response, "4.60")
        self.assertContains(response, "42 reseñas registradas en la fuente")
        self.assertContains(response, "Resumen agregado permitido.")
        self.assertContains(response, "Ver reseñas en Google Maps")
        self.assertNotContains(response, "Fuente inactiva.")

    def test_place_detail_without_external_sources_still_works(self):
        response = self.client.get(self.get_detail_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Este lugar todavía no tiene fuentes externas de reputación registradas en Ítaca.",
        )

    def test_place_detail_main_cta_uses_tracking_for_whatsapp(self):
        self.featured_place.main_cta_type = Place.MainCtaType.WHATSAPP
        self.featured_place.main_cta_label = "Contactar por WhatsApp"
        self.featured_place.save()

        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Contactar por WhatsApp")
        self.assertContains(response, self.get_contact_url("whatsapp"))

    def test_place_detail_share_whatsapp_url_contains_public_place_url(self):
        response = self.client.get(self.get_detail_url())
        public_url = f"http://testserver{self.featured_place.get_absolute_url()}"

        self.assertContains(response, quote(public_url, safe=""))
        self.assertContains(response, "https://wa.me/?text=")

    def test_place_detail_shows_promotion_share_block(self):
        response = self.client.get(self.get_detail_url())

        self.assertContains(response, "Comparte esta landing")
        self.assertContains(response, self.get_promotion_kit_url())
        self.assertContains(response, self.get_qr_url())

    def test_place_detail_share_buttons_include_expected_urls(self):
        response = self.client.get(self.get_detail_url())
        public_url = f"http://testserver{self.featured_place.get_absolute_url()}"

        self.assertContains(response, quote(public_url, safe=""))
        self.assertContains(response, "https://www.facebook.com/sharer/sharer.php?u=")
        self.assertContains(response, "https://twitter.com/intent/tweet")

    def test_place_qr_returns_png_for_active_place(self):
        response = self.client.get(self.get_qr_url())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertGreater(len(response.content), 100)

    def test_place_qr_tracks_qr_view(self):
        response = self.client.get(self.get_qr_url())

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            PlaceLandingEvent.objects.filter(
                place=self.featured_place,
                event_type=PlaceLandingEvent.EventType.QR_VIEW,
            ).exists()
        )

    def test_place_qr_returns_404_for_inactive_destination(self):
        response = self.client.get(
            self.get_qr_url(place=self.featured_place, destination=self.inactive_destination)
        )

        self.assertEqual(response.status_code, 404)

    def test_place_qr_returns_404_for_inactive_place(self):
        response = self.client.get(self.get_qr_url(self.inactive_place))

        self.assertEqual(response.status_code, 404)

    def test_place_qr_returns_404_for_place_from_another_destination(self):
        response = self.client.get(
            self.get_qr_url(place=self.other_destination_place, destination=self.destination)
        )

        self.assertEqual(response.status_code, 404)

    def test_promotion_kit_returns_200_for_active_place(self):
        response = self.client.get(self.get_promotion_kit_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kit de promoción de Sabana Cafe Local")

    def test_promotion_kit_tracks_promotion_kit_view(self):
        response = self.client.get(self.get_promotion_kit_url())

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            PlaceLandingEvent.objects.filter(
                place=self.featured_place,
                event_type=PlaceLandingEvent.EventType.PROMOTION_KIT_VIEW,
            ).exists()
        )

    def test_promotion_kit_shows_public_url_and_suggested_texts(self):
        response = self.client.get(self.get_promotion_kit_url())
        public_url = f"http://testserver{self.featured_place.get_absolute_url()}"

        self.assertContains(response, public_url)
        self.assertContains(response, "WhatsApp Business")
        self.assertContains(response, "Instagram/Facebook")
        self.assertContains(response, "Bio o link corto")
        self.assertContains(response, "Historia o publicación")

    def test_promotion_kit_includes_qr_and_noindex(self):
        response = self.client.get(self.get_promotion_kit_url())

        self.assertContains(response, self.get_qr_url())
        self.assertContains(response, '<meta name="robots" content="noindex,follow">')

    def test_promotion_kit_returns_404_for_inactive_place(self):
        response = self.client.get(self.get_promotion_kit_url(self.inactive_place))

        self.assertEqual(response.status_code, 404)

    def test_promotion_event_post_copy_link_tracks_event(self):
        response = self.client.post(
            self.get_promotion_event_url(),
            data=json.dumps({"event_type": PlaceLandingEvent.EventType.COPY_LINK}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True})
        self.assertTrue(
            PlaceLandingEvent.objects.filter(
                place=self.featured_place,
                event_type=PlaceLandingEvent.EventType.COPY_LINK,
            ).exists()
        )

    def test_promotion_event_post_share_whatsapp_tracks_event(self):
        response = self.client.post(
            self.get_promotion_event_url(),
            data=json.dumps({"event_type": PlaceLandingEvent.EventType.SHARE_WHATSAPP}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            PlaceLandingEvent.objects.filter(
                place=self.featured_place,
                event_type=PlaceLandingEvent.EventType.SHARE_WHATSAPP,
            ).exists()
        )

    def test_promotion_event_post_invalid_type_returns_400(self):
        response = self.client.post(
            self.get_promotion_event_url(),
            data=json.dumps({"event_type": "landing_view"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(PlaceLandingEvent.objects.exists())

    def test_promotion_event_post_for_place_from_another_destination_returns_404(self):
        response = self.client.post(
            self.get_promotion_event_url(
                place=self.other_destination_place,
                destination=self.destination,
            ),
            data=json.dumps({"event_type": PlaceLandingEvent.EventType.COPY_LINK}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(PlaceLandingEvent.objects.exists())

    def test_promotion_event_get_returns_405(self):
        response = self.client.get(self.get_promotion_event_url())

        self.assertEqual(response.status_code, 405)

    def test_place_detail_seo_uses_landing_subheadline(self):
        self.featured_place.landing_subheadline = "Meta description comercial de prueba."
        self.featured_place.save()

        response = self.client.get(self.get_detail_url())
        schema = _extract_json_ld(response)

        self.assertContains(
            response,
            '<meta name="description" content="Meta description comercial de prueba.">',
        )
        self.assertEqual(schema["description"], "Meta description comercial de prueba.")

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
