from django.urls import path

from .views import PlaceContactRedirectView, PlaceDetailView, PlaceListView

app_name = "places"

urlpatterns = [
    path("", PlaceListView.as_view(), name="place_list"),
    path(
        "<slug:place_slug>/contacto/<str:click_type>/",
        PlaceContactRedirectView.as_view(),
        name="place_contact_redirect",
    ),
    path("<slug:place_slug>/", PlaceDetailView.as_view(), name="place_detail"),
]
