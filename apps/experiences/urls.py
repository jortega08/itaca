from django.urls import path

from .views import ExperienceDetailView, ExperienceListView

app_name = "experiences"

urlpatterns = [
    path("", ExperienceListView.as_view(), name="experience_list"),
    path("<slug:experience_slug>/", ExperienceDetailView.as_view(), name="experience_detail"),
]
