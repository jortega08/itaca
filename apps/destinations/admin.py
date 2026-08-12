from django.contrib import admin

from .models import Destination


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "department",
        "region",
        "country",
        "is_featured",
        "is_active",
        "updated_at",
    )
    list_filter = ("country", "region", "department", "is_featured", "is_active")
    search_fields = ("name", "department", "region", "short_description", "tourism_slogan")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (
            "Identidad basica",
            {
                "fields": (
                    "name",
                    "slug",
                    "department",
                    "region",
                    "country",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Narrativa",
            {
                "fields": (
                    "history_summary",
                    "cultural_identity",
                    "tourism_slogan",
                    "visual_theme",
                )
            },
        ),
        (
            "Identidad visual",
            {
                "fields": (
                    "primary_color",
                    "secondary_color",
                    "accent_color",
                    "hero_image",
                    "cover_image",
                )
            },
        ),
        (
            "Geolocalizacion",
            {
                "fields": (
                    "latitude",
                    "longitude",
                    "location",
                )
            },
        ),
        (
            "Estado",
            {
                "fields": (
                    "is_featured",
                    "is_active",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
