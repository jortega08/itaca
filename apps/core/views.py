from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.views.generic import TemplateView

from apps.core.seo import SITE_NAME, SITE_SLOGAN, absolute_url, build_seo_context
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
        canonical_url = absolute_url(self.request, "/")
        context.update(
            build_seo_context(
                self.request,
                title="Ítaca — El viaje empieza aquí",
                description=(
                    "Descubre destinos, lugares, eventos, rutas y experiencias locales "
                    "en Colombia con Ítaca, una plataforma turística multi-destino."
                ),
                path="/",
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "WebSite",
                    "name": SITE_NAME,
                    "description": "Plataforma turística colombiana multi-destino.",
                    "url": canonical_url,
                    "publisher": {
                        "@type": "Organization",
                        "name": SITE_NAME,
                        "url": canonical_url,
                        "slogan": SITE_SLOGAN,
                    },
                },
            )
        )
        return context


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap"))
    lines = [
        "User-agent: *",
        "Allow: /",
        "",
        "Disallow: /admin/",
        "Disallow: /django-admin/",
        "Disallow: /destinos/*/mapa/puntos/",
        "Disallow: /destinos/*/lugares/*/contacto/",
        "Disallow: /destinos/*/lugares/*/qr/",
        "Disallow: /destinos/*/lugares/*/promocion/",
        "",
        f"Sitemap: {sitemap_url}",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


def healthz(request):
    return JsonResponse({"status": "ok"})
