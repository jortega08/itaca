from django.urls import reverse
from django.views.generic import DetailView, ListView

from apps.places.models import Place

from .models import Destination


class DestinationListView(ListView):
    model = Destination
    template_name = "destinations/destination_list.html"
    context_object_name = "destinations"

    def get_queryset(self):
        return Destination.objects.filter(is_active=True).order_by("-is_featured", "name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_destinations_count"] = self.get_queryset().count()
        return context


class DestinationDetailView(DetailView):
    model = Destination
    template_name = "destinations/destination_detail.html"
    context_object_name = "destination"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Destination.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        destination = self.object
        base_path = destination.get_absolute_url()
        context["meta_description"] = (
            destination.short_description
            or destination.tourism_slogan
            or (
                "Explora este destino colombiano en Ítaca: cultura, naturaleza, "
                "alojamientos, restaurantes, eventos y experiencias locales."
            )
        )
        context["future_sections"] = [
            {
                "title": "Lugares",
                "description": (
                    "Restaurantes, hoteles, cabañas, piscinas, cafés y sitios "
                    "turísticos del destino."
                ),
                "url": reverse(
                    "places:place_list",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
            {
                "title": "Mapa",
                "description": (
                    "Ubica visualmente los puntos de interés y planea mejor tu recorrido."
                ),
                "url": reverse(
                    "places:place_map",
                    kwargs={"destination_slug": destination.slug},
                ),
                "is_available": True,
            },
            {
                "title": "Eventos",
                "description": (
                    "Conoce ferias, festivales, encuentros culturales y actividades locales."
                ),
                "url": f"{base_path}eventos/",
                "is_available": False,
            },
            {
                "title": "Rutas",
                "description": (
                    "Explora recorridos sugeridos para vivir el destino de forma organizada."
                ),
                "url": f"{base_path}rutas/",
                "is_available": False,
            },
            {
                "title": "Experiencias",
                "description": (
                    "Descubre actividades locales, naturaleza, gastronomía y cultura."
                ),
                "url": f"{base_path}experiencias/",
                "is_available": False,
            },
        ]
        context["featured_places"] = (
            Place.objects.filter(destination=destination, is_active=True)
            .select_related("category")
            .order_by("-is_featured", "name")[:3]
        )
        return context
