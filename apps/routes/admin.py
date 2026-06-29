from django.contrib import admin

from .models import Route, RouteStop


class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 1
    ordering = ("order",)
    fields = (
        "order",
        "place",
        "title",
        "description",
        "estimated_time",
        "tips",
    )


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "destination",
        "route_type",
        "duration",
        "difficulty",
        "is_featured",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "destination",
        "route_type",
        "difficulty",
        "is_featured",
        "is_active",
    )
    search_fields = (
        "title",
        "short_description",
        "description",
        "recommended_for",
        "destination__name",
    )
    prepopulated_fields = {"slug": ("title",)}
    inlines = (RouteStopInline,)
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
            "Identidad de la ruta",
            {
                "fields": (
                    "title",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Clasificación",
            {
                "fields": (
                    "route_type",
                    "duration",
                    "difficulty",
                    "recommended_for",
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
            "Estado",
            {
                "fields": (
                    "is_featured",
                    "is_active",
                )
            },
        ),
    )


@admin.register(RouteStop)
class RouteStopAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "title",
        "route",
        "place",
        "estimated_time",
        "updated_at",
    )
    list_filter = (
        "route__destination",
        "route",
    )
    search_fields = (
        "title",
        "description",
        "tips",
        "route__title",
        "place__name",
    )
    ordering = ("route", "order")
