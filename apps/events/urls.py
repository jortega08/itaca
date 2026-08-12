from django.urls import path

from .views import (
    EventDetailView,
    EventListView,
    EventProgramItemDetailView,
    EventProgramItemGeoJSONView,
)

app_name = "events"

urlpatterns = [
    path("", EventListView.as_view(), name="event_list"),
    path(
        "<slug:event_slug>/actividad/<slug:activity_slug>/recorrido.geojson",
        EventProgramItemGeoJSONView.as_view(),
        name="event_program_item_geojson",
    ),
    path(
        "<slug:event_slug>/actividad/<slug:activity_slug>/",
        EventProgramItemDetailView.as_view(),
        name="event_program_item_detail",
    ),
    path("<slug:event_slug>/", EventDetailView.as_view(), name="event_detail"),
]
