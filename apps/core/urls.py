from django.urls import path

from .views import HomeView, healthz, robots_txt

app_name = "core"

urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("", HomeView.as_view(), name="home"),
]
