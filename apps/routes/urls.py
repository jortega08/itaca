from django.urls import path

from .views import RouteDetailView, RouteListView

app_name = "routes"

urlpatterns = [
    path("", RouteListView.as_view(), name="route_list"),
    path("<slug:route_slug>/", RouteDetailView.as_view(), name="route_detail"),
]
