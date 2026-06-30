from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.places.models import Category, Place, PlaceContactClick, PlaceLandingEvent
from apps.submissions.models import BusinessSubmission


class AnalyticsDashboardAccessTests(TestCase):
    def setUp(self):
        self.url = reverse("analytics:analytics_dashboard")
        self.user_model = get_user_model()

    def test_dashboard_redirects_anonymous_users(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/django-admin/login/", response["Location"])

    def test_dashboard_redirects_non_staff_users(self):
        user = self.user_model.objects.create_user(
            username="tourist",
            password="test-pass",
        )
        self.client.force_login(user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/django-admin/login/", response["Location"])

    def test_dashboard_returns_200_for_staff_users(self):
        staff_user = self.user_model.objects.create_user(
            username="admin",
            password="test-pass",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Analítica de Ítaca")


class AnalyticsDashboardContentTests(TestCase):
    def setUp(self):
        self.url = reverse("analytics:analytics_dashboard")
        self.staff_user = get_user_model().objects.create_user(
            username="admin",
            password="test-pass",
            is_staff=True,
        )
        self.client.force_login(self.staff_user)

    def test_dashboard_shows_general_metric_cards(self):
        response = self.client.get(self.url)

        self.assertContains(response, "Destinos activos")
        self.assertContains(response, "Landings activas")
        self.assertContains(response, "Eventos activos")
        self.assertContains(response, "Solicitudes pendientes")
        self.assertContains(response, "Clics de contacto totales")

    def test_dashboard_shows_seeded_destination(self):
        call_command("seed_itaca_base", stdout=StringIO())

        response = self.client.get(self.url)

        self.assertContains(response, "Villanueva")
        self.assertContains(response, "Casanare")

    def test_dashboard_shows_contact_click_metrics_and_top_places(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        category = Category.objects.create(name="Restaurantes", is_active=True)
        place = Place.objects.create(
            destination=destination,
            category=category,
            name="Sabana Cafe Local",
            is_active=True,
        )
        PlaceContactClick.objects.create(
            place=place,
            destination=destination,
            click_type=PlaceContactClick.ClickType.WHATSAPP,
            ip_address="203.0.113.10",
            user_agent="Analytics tests",
        )

        response = self.client.get(self.url)

        self.assertContains(response, "WhatsApp")
        self.assertContains(response, "Sabana Cafe Local")
        self.assertContains(response, "Landings comerciales")
        self.assertContains(response, "Landings más contactadas")

    def test_dashboard_shows_landing_analytics_metrics_and_ranking(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        category = Category.objects.create(name="Restaurantes", is_active=True)
        place = Place.objects.create(
            destination=destination,
            category=category,
            name="Sabana Cafe Local",
            is_active=True,
        )
        PlaceLandingEvent.objects.create(
            place=place,
            event_type=PlaceLandingEvent.EventType.LANDING_VIEW,
            source_path=place.get_absolute_url(),
        )
        PlaceLandingEvent.objects.create(
            place=place,
            event_type=PlaceLandingEvent.EventType.QR_VIEW,
            source_path=f"{place.get_absolute_url()}qr/",
        )
        PlaceLandingEvent.objects.create(
            place=place,
            event_type=PlaceLandingEvent.EventType.COPY_LINK,
            source_path=place.get_absolute_url(),
        )
        PlaceLandingEvent.objects.create(
            place=place,
            event_type=PlaceLandingEvent.EventType.SHARE_WHATSAPP,
            source_path=place.get_absolute_url(),
        )
        PlaceContactClick.objects.create(
            place=place,
            destination=destination,
            click_type=PlaceContactClick.ClickType.WHATSAPP,
            ip_address="203.0.113.10",
            user_agent="Analytics tests",
        )

        response = self.client.get(self.url)

        self.assertContains(response, "Analítica de landings comerciales")
        self.assertContains(response, "Total de eventos de landing")
        self.assertContains(response, "Vistas de landing")
        self.assertContains(response, "Vistas de QR")
        self.assertContains(response, "Copias de enlace")
        self.assertContains(response, "Compartidos por WhatsApp")
        self.assertContains(response, "Landings más vistas")
        self.assertContains(response, "Sabana Cafe Local")

    def test_dashboard_shows_recent_business_submissions(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        category = Category.objects.create(name="Restaurantes", is_active=True)
        BusinessSubmission.objects.create(
            destination=destination,
            category=category,
            business_name="Restaurante de prueba",
            submission_type=BusinessSubmission.SubmissionType.RESTAURANT,
            contact_person="Persona de prueba",
            whatsapp_number="+57 300 000 0000",
            status=BusinessSubmission.Status.PENDING,
        )

        response = self.client.get(self.url)

        self.assertContains(response, "Restaurante de prueba")
        self.assertContains(response, "Persona de prueba")
        self.assertContains(response, "Pendiente")
