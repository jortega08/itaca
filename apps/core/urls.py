from django.urls import path

from .views import HomeView, robots_txt

app_name = "core"

urlpatterns = [
    path("robots.txt", robots_txt, name="robots_txt"),
    path("", HomeView.as_view(), name="home"),
]
