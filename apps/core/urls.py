from django.urls import path

from .views import GlobalSearchView, HomeView, healthz, robots_txt

app_name = "core"

urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("buscar/", GlobalSearchView.as_view(), name="global_search"),
    path("", HomeView.as_view(), name="home"),
]
