from django.urls import path

from .views import (
    BusinessSubmissionCreateView,
    BusinessSubmissionSuccessView,
    DestinationBusinessSubmissionCreateView,
)

app_name = "submissions"

urlpatterns = [
    path(
        "registrar-negocio/gracias/",
        BusinessSubmissionSuccessView.as_view(),
        name="business_submission_success",
    ),
    path(
        "registrar-negocio/",
        BusinessSubmissionCreateView.as_view(),
        name="business_submission_create",
    ),
    path(
        "destinos/<slug:destination_slug>/registrar-negocio/",
        DestinationBusinessSubmissionCreateView.as_view(),
        name="destination_business_submission_create",
    ),
]
