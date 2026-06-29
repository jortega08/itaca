from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "destination",
        "category",
        "start_date",
        "end_date",
        "is_featured",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "destination",
        "category",
        "start_date",
        "is_featured",
        "is_active",
    )
    search_fields = (
        "title",
        "short_description",
        "description",
        "location_name",
        "address",
        "organizer_name",
        "destination__name",
    )
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (
            "Destino",
            {
                "fields": (
                    "destination",
                    "slug",
                )
            },
        ),
        (
            "Identidad del evento",
            {
                "fields": (
                    "title",
                    "category",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Fechas y horarios",
            {
                "fields": (
                    "start_date",
                    "end_date",
                    "start_time",
                    "end_time",
                )
            },
        ),
        (
            "Ubicación",
            {
                "fields": (
                    "location_name",
                    "address",
                    "latitude",
                    "longitude",
                    "location",
                )
            },
        ),
        (
            "Imagen",
            {
                "fields": (
                    "cover_image",
                )
            },
        ),
        (
            "Organizador y contacto",
            {
                "fields": (
                    "organizer_name",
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
    readonly_fields = ("location",)
