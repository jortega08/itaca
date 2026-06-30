from django.urls import path

from .views import (
    PlaceContactRedirectView,
    PlaceDetailView,
    PlaceListView,
    PlaceMapPointsView,
    PlaceMapView,
    PlacePromotionEventView,
    PlacePromotionKitView,
    PlaceQRCodeView,
)

app_name = "places"

urlpatterns = [
    path("lugares/", PlaceListView.as_view(), name="place_list"),
    path(
        "lugares/<slug:place_slug>/contacto/<str:click_type>/",
        PlaceContactRedirectView.as_view(),
        name="place_contact_redirect",
    ),
    path("lugares/<slug:place_slug>/qr/", PlaceQRCodeView.as_view(), name="place_qr"),
    path(
        "lugares/<slug:place_slug>/promocion/",
        PlacePromotionKitView.as_view(),
        name="place_promotion_kit",
    ),
    path(
        "lugares/<slug:place_slug>/promocion/evento/",
        PlacePromotionEventView.as_view(),
        name="place_promotion_event",
    ),
    path("lugares/<slug:place_slug>/", PlaceDetailView.as_view(), name="place_detail"),
    path("mapa/", PlaceMapView.as_view(), name="place_map"),
    path("mapa/puntos/", PlaceMapPointsView.as_view(), name="place_map_points"),
]
