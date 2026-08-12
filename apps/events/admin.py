from django.contrib import admin
from django.contrib.gis import admin as gis_admin
from django.contrib.gis.db import models as gis_models
from django.contrib.gis.forms.widgets import OSMWidget
from django.urls import reverse
from django.utils.html import format_html

from .models import Event, EventDay, EventProgramItem, EventProgramPoint, EventSource


GIS_WIDGET = OSMWidget(
    attrs={
        "map_width": 800,
        "map_height": 420,
        "default_lat": 4.5709,
        "default_lon": -74.2973,
        "default_zoom": 5,
    }
)
GIS_FORMFIELD_OVERRIDES = {
    gis_models.PointField: {"widget": GIS_WIDGET},
    gis_models.LineStringField: {"widget": GIS_WIDGET},
}


class OfficialSourceFilter(admin.SimpleListFilter):
    title = "fuente oficial"
    parameter_name = "official_source"

    def lookups(self, request, model_admin):
        return (("yes", "Con fuente oficial"), ("no", "Sin fuente oficial"))

    def queryset(self, request, queryset):
        if self.value() == "yes":
            return queryset.filter(sources__is_official=True).distinct()
        if self.value() == "no":
            return queryset.exclude(sources__is_official=True)
        return queryset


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
        ("title", "slug"),
        "description",
        ("category", "performer"),
        ("venue_name", "place"),
        ("start_point", "end_point"),
        "route_summary",
        "route_notes",
        ("has_detail_page", "route_distance_km"),
        "route_geometry",
        ("start_location", "end_location"),
        "address",
        "location",
        "external_map_url",
        ("is_featured", "is_active"),
    )
    extra = 1
    formfield_overrides = GIS_FORMFIELD_OVERRIDES


class EventProgramPointInline(admin.StackedInline):
    model = EventProgramPoint
    fields = (
        ("name", "point_type"),
        "description",
        "location",
        ("order", "is_active"),
    )
    extra = 0
    formfield_overrides = GIS_FORMFIELD_OVERRIDES


class EventSourceInline(admin.TabularInline):
    model = EventSource
    fields = ("publisher", "scope", "is_official", "is_primary", "checked_at")
    extra = 0
    show_change_link = True


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "destination",
        "category",
        "start_date",
        "end_date",
        "verification_status",
        "program_status",
        "is_featured",
        "is_active",
    )
    list_filter = (
        "destination",
        "category",
        "verification_status",
        "program_status",
        OfficialSourceFilter,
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
    inlines = (EventSourceInline, EventDayInline)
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
                    "program_status",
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


@admin.register(EventSource)
class EventSourceAdmin(admin.ModelAdmin):
    list_display = (
        "publisher",
        "event",
        "scope",
        "source_type",
        "is_official",
        "is_primary",
        "checked_at",
    )
    list_filter = ("source_type", "scope", "is_official", "is_primary", "checked_at")
    search_fields = ("title", "publisher", "url", "event__title")
    autocomplete_fields = ("event",)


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
class EventProgramItemAdmin(gis_admin.GISModelAdmin):
    list_display = (
        "title",
        "event_day",
        "start_time",
        "venue",
        "category",
        "has_detail_page",
        "is_featured",
        "is_active",
    )
    list_filter = (
        "event_day__event__destination",
        "event_day__event",
        "category",
        "has_detail_page",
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
    prepopulated_fields = {"slug": ("title",)}
    inlines = (EventProgramPointInline,)
    formfield_overrides = GIS_FORMFIELD_OVERRIDES
    fieldsets = (
        (
            "Datos generales",
            {
                "fields": (
                    "event_day",
                    ("title", "slug"),
                    "description",
                    ("start_time", "end_time", "order"),
                    ("category", "performer"),
                    ("venue_name", "place"),
                    "address",
                    "location",
                    "external_map_url",
                    ("is_featured", "is_active"),
                )
            },
        ),
        ("Landing pública", {"fields": ("has_detail_page",)}),
        (
            "Recorrido",
            {
                "fields": (
                    ("start_point", "end_point"),
                    "route_summary",
                    "route_notes",
                    "route_distance_km",
                )
            },
        ),
        (
            "Geometría",
            {
                "fields": (
                    "route_geometry",
                    ("start_location", "end_location"),
                )
            },
        ),
    )

    @admin.display(description="Escenario")
    def venue(self, obj):
        return obj.get_venue_display() or "—"


@admin.register(EventProgramPoint)
class EventProgramPointAdmin(gis_admin.GISModelAdmin):
    list_display = ("name", "program_item", "point_type", "order", "is_active")
    list_filter = (
        "point_type",
        "is_active",
        "program_item__event_day__event__destination",
        "program_item__event_day__event",
    )
    search_fields = ("name", "description", "program_item__title")
    autocomplete_fields = ("program_item",)
    formfield_overrides = GIS_FORMFIELD_OVERRIDES
