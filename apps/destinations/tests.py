import json
import re
from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse

from apps.events.models import Event
from apps.experiences.models import Experience
from apps.routes.models import Route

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

    def test_region_uses_colombian_territorial_choices(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            region=Destination.Region.ORINOQUIA,
        )

        self.assertEqual(destination.get_region_display(), "Orinoquía")
        self.assertEqual(len(Destination.Region.choices), 6)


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

    def test_filters_destinations_by_region(self):
        Destination.objects.create(
            name="Destino Llanero",
            department="Meta",
            region=Destination.Region.ORINOQUIA,
            is_active=True,
        )
        Destination.objects.create(
            name="Destino Caribeño",
            department="Bolívar",
            region=Destination.Region.CARIBBEAN,
            is_active=True,
        )

        response = self.client.get(
            reverse("destinations:destination_list"),
            {"region": Destination.Region.ORINOQUIA},
        )

        self.assertContains(response, "Destino Llanero")
        self.assertNotContains(response, "Destino Caribeño")

    def test_combines_query_region_and_department_filters(self):
        Destination.objects.create(
            name="Villanueva Viva",
            department="Casanare",
            region=Destination.Region.ORINOQUIA,
            is_active=True,
        )
        Destination.objects.create(
            name="Villanueva Alterna",
            department="Meta",
            region=Destination.Region.ORINOQUIA,
            is_active=True,
        )

        response = self.client.get(
            reverse("destinations:destination_list"),
            {"q": "Villanueva", "region": "orinoquia", "department": "Casanare"},
        )

        self.assertContains(response, "Villanueva Viva")
        self.assertNotContains(response, "Villanueva Alterna")

    def test_filters_by_department_without_region(self):
        Destination.objects.create(
            name="Villa Casanare",
            department="Casanare",
            is_active=True,
        )
        Destination.objects.create(
            name="Villa Meta",
            department="Meta",
            region=Destination.Region.ORINOQUIA,
            is_active=True,
        )

        response = self.client.get(
            reverse("destinations:destination_list"),
            {"department": "Casanare"},
        )

        self.assertContains(response, "Villa Casanare")
        self.assertNotContains(response, "Villa Meta")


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

    def test_destination_detail_includes_tourist_destination_schema(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            short_description="Naturaleza, descanso y cultura llanera.",
            latitude="4.612000",
            longitude="-72.927000",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())
        html = response.content.decode()
        schema = _extract_json_ld(response)

        self.assertIn(
            f'<link rel="canonical" href="http://testserver{destination.get_absolute_url()}">',
            html,
        )
        self.assertIn('property="og:title"', html)
        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "TouristDestination")
        self.assertEqual(schema["name"], "Villanueva")
        self.assertEqual(schema["geo"]["latitude"], 4.612)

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

    def test_destination_detail_links_to_event_list(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(
            response,
            reverse("events:event_list", kwargs={"destination_slug": destination.slug}),
        )

    def test_destination_detail_shows_upcoming_events(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        Event.objects.create(
            destination=destination,
            title="Encuentro Cultural Itaca",
            start_date=date.today() + timedelta(days=15),
            short_description="Evento proximo de prueba.",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(response, "Próximos eventos")
        self.assertContains(response, "Encuentro Cultural Itaca")

    def test_destination_detail_links_to_route_list(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(
            response,
            reverse("routes:route_list", kwargs={"destination_slug": destination.slug}),
        )

    def test_destination_detail_shows_featured_routes(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        Route.objects.create(
            destination=destination,
            title="Plan familiar de un dia",
            short_description="Ruta destacada de prueba.",
            duration="1 dia",
            is_featured=True,
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(response, "Rutas recomendadas")
        self.assertContains(response, "Plan familiar de un dia")

    def test_destination_detail_links_to_experience_list(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(
            response,
            reverse("experiences:experience_list", kwargs={"destination_slug": destination.slug}),
        )

    def test_destination_detail_shows_featured_experiences(self):
        destination = Destination.objects.create(
            name="Villanueva",
            department="Casanare",
            is_active=True,
        )
        Experience.objects.create(
            destination=destination,
            title="Experiencia de cacao local",
            short_description="Experiencia destacada de prueba.",
            duration="2 horas",
            is_featured=True,
            is_active=True,
        )

        response = self.client.get(destination.get_absolute_url())

        self.assertContains(response, "Experiencias destacadas")
        self.assertContains(response, "Experiencia de cacao local")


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
