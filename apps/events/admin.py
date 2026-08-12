from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Event, EventDay, EventProgramItem


class EventDayInline(admin.TabularInline):
    model = EventDay
    fields = ("date", "title", "order", "is_active", "edit_program")
    readonly_fields = ("edit_program",)
    extra = 1
    show_change_link = True

    @admin.display(description="Actividades")
    def edit_program(self, obj):
        if not obj.pk:
            return "Guarda el día para añadir actividades."
        url = reverse("admin:events_eventday_change", args=[obj.pk])
        return format_html('<a href="{}">Administrar programación</a>', url)


class EventProgramItemInline(admin.StackedInline):
    model = EventProgramItem
    fields = (
        ("start_time", "end_time", "order"),
        "title",
        "description",
        ("category", "performer"),
        ("venue_name", "place"),
        "address",
        "location",
        "external_map_url",
        ("is_featured", "is_active"),
    )
    extra = 1


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "destination",
        "category",
        "start_date",
        "end_date",
        "verification_status",
        "is_featured",
        "is_active",
    )
    list_filter = (
        "destination",
        "category",
        "verification_status",
        "start_date",
        "is_featured",
        "is_active",
    )
    search_fields = (
        "title",
        "subtitle",
        "short_intro",
        "short_description",
        "description",
        "location_name",
        "organizer_name",
        "source_name",
        "destination__name",
    )
    prepopulated_fields = {"slug": ("title",)}
    inlines = (EventDayInline,)
    fieldsets = (
        (
            "Información principal",
            {
                "fields": (
                    "destination",
                    "title",
                    "slug",
                    "subtitle",
                    "category",
                    "short_intro",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Fechas y ubicación",
            {
                "fields": (
                    ("start_date", "end_date"),
                    ("start_time", "end_time"),
                    "location_name",
                    "address",
                    ("latitude", "longitude"),
                    "location",
                )
            },
        ),
        (
            "Presentación comercial",
            {
                "fields": (
                    "hero_image",
                    "cover_image",
                    "recommended_for",
                    "is_free",
                )
            },
        ),
        (
            "Información práctica",
            {
                "fields": (
                    "practical_info",
                    "transport_info",
                    "parking_info",
                    "accessibility_info",
                )
            },
        ),
        (
            "Entradas y organización",
            {
                "fields": (
                    "organizer_name",
                    "ticket_url",
                    "website_url",
                    "contact_phone",
                    "contact_whatsapp",
                    "contact_email",
                    "instagram_url",
                )
            },
        ),
        (
            "Verificación y fuentes",
            {
                "fields": (
                    "verification_status",
                    "source_name",
                    "source_url",
                    "last_verified_at",
                )
            },
        ),
        (
            "Publicación",
            {"fields": (("is_featured", "is_active"),)},
        ),
    )
    readonly_fields = ("location",)


@admin.register(EventDay)
class EventDayAdmin(admin.ModelAdmin):
    list_display = ("display_title", "event", "date", "order", "is_active")
    list_filter = ("event__destination", "event", "date", "is_active")
    search_fields = ("title", "description", "event__title")
    autocomplete_fields = ("event",)
    inlines = (EventProgramItemInline,)

    @admin.display(description="Día")
    def display_title(self, obj):
        return obj.title or obj.date


@admin.register(EventProgramItem)
class EventProgramItemAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "event_day",
        "start_time",
        "venue",
        "category",
        "is_featured",
        "is_active",
    )
    list_filter = (
        "event_day__event__destination",
        "event_day__event",
        "category",
        "is_featured",
        "is_active",
    )
    search_fields = (
        "title",
        "description",
        "venue_name",
        "performer",
        "event_day__event__title",
    )
    autocomplete_fields = ("event_day", "place")

    @admin.display(description="Escenario")
    def venue(self, obj):
        return obj.get_venue_display() or "—"
