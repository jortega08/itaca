from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.core.sitemaps import sitemaps

from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

urlpatterns = [
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("admin/", include(wagtailadmin_urls)),
    path("admin-analytics/", include("apps.analytics.urls")),
    path("django-admin/", admin.site.urls),
    path("documents/", include(wagtaildocs_urls)),
    path("", include("apps.submissions.urls")),
    path("destinos/<slug:destination_slug>/eventos/", include("apps.events.urls")),
    path("destinos/<slug:destination_slug>/rutas/", include("apps.routes.urls")),
    path("destinos/<slug:destination_slug>/experiencias/", include("apps.experiences.urls")),
    path("destinos/<slug:destination_slug>/", include("apps.places.urls")),
    path("destinos/", include("apps.destinations.urls")),
    path("", include("apps.core.urls")),
]

# Wagtail page routing remains last so project URLs can grow before the CMS catch-all.
urlpatterns += [
    path("", include(wagtail_urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
