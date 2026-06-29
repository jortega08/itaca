from django.contrib import admin

from .models import Experience


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "destination",
        "experience_type",
        "duration",
        "price_reference",
        "is_featured",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "destination",
        "experience_type",
        "is_featured",
        "is_active",
    )
    search_fields = (
        "title",
        "short_description",
        "description",
        "recommended_for",
        "contact_name",
        "destination__name",
        "place__name",
    )
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (
            "Destino y lugar asociado",
            {
                "fields": (
                    "destination",
                    "place",
                )
            },
        ),
        (
            "Identidad de la experiencia",
            {
                "fields": (
                    "title",
                    "slug",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Clasificacion",
            {
                "fields": (
                    "experience_type",
                    "duration",
                    "recommended_for",
                    "price_reference",
                )
            },
        ),
        (
            "Detalles practicos",
            {
                "fields": (
                    "requirements",
                    "includes",
                    "not_includes",
                )
            },
        ),
        (
            "Ubicacion",
            {
                "fields": (
                    "meeting_point",
                    "latitude",
                    "longitude",
                    "location",
                )
            },
        ),
        ("Imagen", {"fields": ("cover_image",)}),
        (
            "Contacto",
            {
                "fields": (
                    "contact_name",
                    "contact_phone",
                    "contact_whatsapp",
                    "contact_email",
                    "website_url",
                    "instagram_url",
                )
            },
        ),
        (
            "Estado",
            {
                "fields": (
                    "is_featured",
                    "is_active",
                )
            },
        ),
    )
