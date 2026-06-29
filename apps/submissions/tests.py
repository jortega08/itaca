from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.destinations.models import Destination
from apps.places.models import Category, Place

from .admin import convert_selected_to_places
from .forms import BusinessSubmissionForm
from .models import BusinessSubmission
from .services import convert_submission_to_place


class BusinessSubmissionModelTests(TestCase):
    def test_submission_defaults_to_pending(self):
        submission = BusinessSubmission.objects.create(
            business_name="Restaurante de prueba",
            submission_type=BusinessSubmission.SubmissionType.RESTAURANT,
            contact_person="Persona de prueba",
            whatsapp_number="+57 300 000 0000",
        )

        self.assertEqual(submission.status, BusinessSubmission.Status.PENDING)

    def test_has_contact_info_returns_true_with_phone_whatsapp_or_email(self):
        self.assertTrue(BusinessSubmission(phone="123").has_contact_info())
        self.assertTrue(BusinessSubmission(whatsapp_number="123").has_contact_info())
        self.assertTrue(BusinessSubmission(email="correo@example.com").has_contact_info())

    def test_has_contact_info_returns_false_without_contact_channels(self):
        self.assertFalse(BusinessSubmission().has_contact_info())


class BusinessSubmissionFormTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        self.inactive_destination = Destination.objects.create(
            name="Destino Inactivo",
            department="Meta",
            is_active=False,
        )
        self.category = Category.objects.create(name="Restaurantes", is_active=True)
        self.inactive_category = Category.objects.create(name="Oculta", is_active=False)

    def valid_payload(self, **overrides):
        payload = {
            "destination": self.destination.pk,
            "business_name": "Restaurante de prueba",
            "submission_type": BusinessSubmission.SubmissionType.RESTAURANT,
            "category": self.category.pk,
            "contact_person": "Persona de prueba",
            "contact_role": "Propietaria",
            "phone": "",
            "whatsapp_number": "+57 300 000 0000",
            "email": "",
            "address": "Direccion de prueba",
            "neighborhood_or_sector": "Centro",
            "short_description": "Descripcion corta.",
            "description": "Descripcion amplia.",
            "services_text": "Wi-Fi, parqueadero",
            "price_range": "Consultar",
            "opening_hours": "Lunes a sabado",
            "website_url": "",
            "instagram_url": "",
            "facebook_url": "",
            "latitude": "",
            "longitude": "",
        }
        payload.update(overrides)
        return payload

    def test_form_is_valid_with_whatsapp(self):
        form = BusinessSubmissionForm(data=self.valid_payload())

        self.assertTrue(form.is_valid(), form.errors)

    def test_form_is_valid_with_email(self):
        form = BusinessSubmissionForm(
            data=self.valid_payload(whatsapp_number="", email="contacto@example.com")
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_form_is_invalid_without_contact_channel(self):
        form = BusinessSubmissionForm(
            data=self.valid_payload(phone="", whatsapp_number="", email="")
        )

        self.assertFalse(form.is_valid())
        self.assertIn("__all__", form.errors)

    def test_form_only_allows_active_destinations(self):
        form = BusinessSubmissionForm()

        self.assertIn(self.destination, form.fields["destination"].queryset)
        self.assertNotIn(self.inactive_destination, form.fields["destination"].queryset)

    def test_form_only_allows_active_categories(self):
        form = BusinessSubmissionForm()

        self.assertIn(self.category, form.fields["category"].queryset)
        self.assertNotIn(self.inactive_category, form.fields["category"].queryset)

    def test_form_does_not_expose_status_or_audit_fields(self):
        form = BusinessSubmissionForm()

        for field_name in (
            "status",
            "admin_notes",
            "source_url",
            "ip_address",
            "user_agent",
            "created_at",
            "updated_at",
        ):
            self.assertNotIn(field_name, form.fields)

    def test_fixed_destination_form_locks_destination(self):
        form = BusinessSubmissionForm(fixed_destination=self.destination)

        self.assertTrue(form.fields["destination"].disabled)
        self.assertEqual(form.fields["destination"].initial, self.destination)


class BusinessSubmissionViewTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        self.other_destination = Destination.objects.create(
            name="Yopal",
            department="Casanare",
            is_active=True,
        )
        self.inactive_destination = Destination.objects.create(
            name="Destino Inactivo",
            department="Meta",
            is_active=False,
        )
        self.category = Category.objects.create(name="Restaurantes", is_active=True)

    def valid_payload(self, **overrides):
        payload = {
            "destination": self.destination.pk,
            "business_name": "Restaurante de prueba",
            "submission_type": BusinessSubmission.SubmissionType.RESTAURANT,
            "category": self.category.pk,
            "contact_person": "Persona de prueba",
            "contact_role": "Administradora",
            "phone": "",
            "whatsapp_number": "+57 300 000 0000",
            "email": "",
            "address": "Direccion de prueba",
            "neighborhood_or_sector": "Centro",
            "short_description": "Descripcion corta.",
            "description": "Descripcion amplia.",
            "services_text": "Comida tipica",
            "price_range": "Consultar",
            "opening_hours": "Todos los dias",
            "website_url": "",
            "instagram_url": "",
            "facebook_url": "",
            "latitude": "",
            "longitude": "",
        }
        payload.update(overrides)
        return payload

    def test_global_submission_form_returns_200(self):
        response = self.client.get(reverse("submissions:business_submission_create"))

        self.assertEqual(response.status_code, 200)

    def test_global_submission_form_includes_seo_metadata(self):
        response = self.client.get(reverse("submissions:business_submission_create"))
        html = response.content.decode()

        self.assertIn("<title>Registrar negocio — Ítaca</title>", html)
        self.assertIn('name="description"', html)
        self.assertIn(
            '<link rel="canonical" href="http://testserver/registrar-negocio/">',
            html,
        )

    def test_valid_global_post_creates_pending_submission(self):
        response = self.client.post(
            reverse("submissions:business_submission_create"),
            self.valid_payload(status=BusinessSubmission.Status.APPROVED),
        )

        self.assertRedirects(response, reverse("submissions:business_submission_success"))
        submission = BusinessSubmission.objects.get()
        self.assertEqual(submission.status, BusinessSubmission.Status.PENDING)
        self.assertEqual(submission.destination, self.destination)

    def test_valid_global_post_saves_audit_fields(self):
        response = self.client.post(
            reverse("submissions:business_submission_create"),
            self.valid_payload(),
            HTTP_USER_AGENT="Itaca Test Browser",
            HTTP_X_FORWARDED_FOR="203.0.113.10, 10.0.0.1",
        )

        self.assertEqual(response.status_code, 302)
        submission = BusinessSubmission.objects.get()
        self.assertEqual(submission.ip_address, "203.0.113.10")
        self.assertEqual(submission.user_agent, "Itaca Test Browser")
        self.assertIn("/registrar-negocio/", submission.source_url)

    def test_destination_submission_form_returns_200_for_active_destination(self):
        response = self.client.get(
            reverse(
                "submissions:destination_business_submission_create",
                kwargs={"destination_slug": self.destination.slug},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_destination_submission_form_returns_404_for_inactive_destination(self):
        response = self.client.get(
            reverse(
                "submissions:destination_business_submission_create",
                kwargs={"destination_slug": self.inactive_destination.slug},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_valid_destination_post_uses_destination_from_url(self):
        response = self.client.post(
            reverse(
                "submissions:destination_business_submission_create",
                kwargs={"destination_slug": self.destination.slug},
            ),
            self.valid_payload(destination=self.other_destination.pk),
        )

        self.assertRedirects(response, reverse("submissions:business_submission_success"))
        submission = BusinessSubmission.objects.get()
        self.assertEqual(submission.destination, self.destination)

    def test_success_page_returns_200(self):
        response = self.client.get(reverse("submissions:business_submission_success"))

        self.assertEqual(response.status_code, 200)

    def test_success_page_shows_review_message(self):
        response = self.client.get(reverse("submissions:business_submission_success"))

        self.assertContains(response, "Revisaremos los datos")


class BusinessSubmissionConversionTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        self.category = Category.objects.create(name="Restaurantes", is_active=True)

    def create_submission(self, **overrides):
        defaults = {
            "destination": self.destination,
            "category": self.category,
            "business_name": "Restaurante de prueba",
            "submission_type": BusinessSubmission.SubmissionType.RESTAURANT,
            "contact_person": "Persona de prueba",
            "phone": "601 000 0000",
            "whatsapp_number": "+57 300 000 0000",
            "email": "contacto@example.com",
            "address": "Direccion de prueba",
            "neighborhood_or_sector": "Centro",
            "short_description": "Descripcion corta.",
            "description": "Descripcion amplia.",
            "services_text": "Wi-Fi\nParqueadero",
            "price_range": "Consultar",
            "opening_hours": "Todos los dias",
            "website_url": "https://example.com",
            "instagram_url": "https://www.instagram.com/",
            "facebook_url": "https://www.facebook.com/",
            "latitude": "4.609710",
            "longitude": "-72.929160",
        }
        defaults.update(overrides)
        return BusinessSubmission.objects.create(**defaults)

    def test_valid_submission_converts_to_place(self):
        submission = self.create_submission()

        place = convert_submission_to_place(submission)

        self.assertEqual(place.destination, self.destination)
        self.assertEqual(place.name, "Restaurante de prueba")
        self.assertEqual(place.category, self.category)

    def test_converted_place_is_not_public_by_default(self):
        submission = self.create_submission()

        place = convert_submission_to_place(submission)

        self.assertFalse(place.is_active)
        self.assertFalse(place.is_verified)
        self.assertFalse(place.is_featured)

    def test_submission_is_marked_as_converted_with_place_reference(self):
        submission = self.create_submission()

        place = convert_submission_to_place(submission)
        submission.refresh_from_db()

        self.assertEqual(submission.status, BusinessSubmission.Status.CONVERTED)
        self.assertEqual(submission.converted_place, place)
        self.assertIn(f"Place ID {place.pk}", submission.admin_notes)

    def test_copies_main_fields_to_place(self):
        submission = self.create_submission()

        place = convert_submission_to_place(submission)

        self.assertEqual(place.short_description, submission.short_description)
        self.assertIn(submission.description, place.description)
        self.assertEqual(place.address, submission.address)
        self.assertEqual(place.neighborhood_or_sector, submission.neighborhood_or_sector)
        self.assertEqual(place.phone, submission.phone)
        self.assertEqual(place.whatsapp_number, submission.whatsapp_number)
        self.assertEqual(place.email, submission.email)
        self.assertEqual(place.website_url, submission.website_url)
        self.assertEqual(place.instagram_url, submission.instagram_url)
        self.assertEqual(place.facebook_url, submission.facebook_url)
        self.assertEqual(place.price_range, submission.price_range)
        self.assertEqual(place.opening_hours, submission.opening_hours)
        self.assertEqual(place.latitude, submission.latitude)
        self.assertEqual(place.longitude, submission.longitude)

    def test_services_text_is_appended_without_creating_services(self):
        submission = self.create_submission()

        place = convert_submission_to_place(submission)

        self.assertIn("Servicios indicados por el solicitante:", place.description)
        self.assertIn("Wi-Fi", place.description)
        self.assertEqual(place.services.count(), 0)

    def test_submission_without_destination_does_not_convert(self):
        submission = self.create_submission(destination=None)

        with self.assertRaises(ValidationError):
            convert_submission_to_place(submission)

        self.assertEqual(Place.objects.count(), 0)

    def test_submission_without_category_does_not_convert(self):
        submission = self.create_submission(category=None)

        with self.assertRaises(ValidationError):
            convert_submission_to_place(submission)

        self.assertEqual(Place.objects.count(), 0)

    def test_already_converted_submission_does_not_create_second_place(self):
        submission = self.create_submission()
        convert_submission_to_place(submission)
        submission.refresh_from_db()

        with self.assertRaises(ValidationError):
            convert_submission_to_place(submission)

        self.assertEqual(Place.objects.count(), 1)

    def test_slug_conflict_generates_alternate_slug(self):
        Place.objects.create(
            destination=self.destination,
            category=self.category,
            name="Restaurante de prueba",
        )
        submission = self.create_submission()

        place = convert_submission_to_place(submission)

        self.assertEqual(place.slug, "restaurante-de-prueba-2")

    def test_admin_action_converts_valid_submission(self):
        submission = self.create_submission()
        admin = DummySubmissionAdmin()

        convert_selected_to_places(
            admin,
            request=object(),
            queryset=BusinessSubmission.objects.filter(pk=submission.pk),
        )

        submission.refresh_from_db()
        self.assertEqual(submission.status, BusinessSubmission.Status.CONVERTED)
        self.assertIsNotNone(submission.converted_place)
        self.assertEqual(Place.objects.count(), 1)

    def test_admin_action_does_not_convert_invalid_submission(self):
        submission = self.create_submission(destination=None)
        admin = DummySubmissionAdmin()

        convert_selected_to_places(
            admin,
            request=object(),
            queryset=BusinessSubmission.objects.filter(pk=submission.pk),
        )

        submission.refresh_from_db()
        self.assertIsNone(submission.converted_place)
        self.assertEqual(Place.objects.count(), 0)
        self.assertTrue(any(message["level"] for message in admin.messages))

    def test_admin_action_does_not_publish_created_place(self):
        submission = self.create_submission()
        admin = DummySubmissionAdmin()

        convert_selected_to_places(
            admin,
            request=object(),
            queryset=BusinessSubmission.objects.filter(pk=submission.pk),
        )

        place = Place.objects.get()
        self.assertFalse(place.is_active)


class DummySubmissionAdmin:
    def __init__(self):
        self.messages = []

    def message_user(self, request, message, level=None):
        self.messages.append({"message": message, "level": level})
