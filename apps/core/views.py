from django.views.generic import TemplateView

from apps.destinations.models import Destination


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        active_destinations = Destination.objects.filter(is_active=True).order_by(
            "-is_featured",
            "name",
        )
        featured_destinations = list(active_destinations.filter(is_featured=True)[:6])

        context["home_destinations"] = (
            featured_destinations if featured_destinations else list(active_destinations[:6])
        )
        context["active_destinations_count"] = active_destinations.count()
        context["has_featured_destinations"] = bool(featured_destinations)
        return context
