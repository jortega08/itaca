from django.contrib import admin

from .models import Category, Place, PlaceContactClick, PlaceImage, Service


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "color", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon_name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


class PlaceImageInline(admin.TabularInline):
    model = PlaceImage
    extra = 1
    fields = ("image", "alt_text", "order", "is_active")


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "destination",
        "category",
        "neighborhood_or_sector",
        "is_featured",
        "is_verified",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "destination",
        "category",
        "is_featured",
        "is_verified",
        "is_active",
    )
    search_fields = (
        "name",
        "address",
        "neighborhood_or_sector",
        "destination__name",
        "category__name",
    )
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("services",)
    readonly_fields = ("created_at", "updated_at")
    inlines = (PlaceImageInline,)
    fieldsets = (
        (
            "Destino y categoria",
            {
                "fields": (
                    "destination",
                    "category",
                )
            },
        ),
        (
            "Identidad del lugar",
            {
                "fields": (
                    "name",
                    "slug",
                    "short_description",
                )
            },
        ),
        (
            "Descripcion",
            {
                "fields": (
                    "description",
                )
            },
        ),
        (
            "Ubicacion",
            {
                "fields": (
                    "address",
                    "neighborhood_or_sector",
                    "latitude",
                    "longitude",
                    "location",
                )
            },
        ),
        (
            "Contacto",
            {
                "fields": (
                    "phone",
                    "whatsapp_number",
                    "email",
                    "website_url",
                    "instagram_url",
                    "facebook_url",
                )
            },
        ),
        (
            "Servicios y precios",
            {
                "fields": (
                    "price_range",
                    "opening_hours",
                    "services",
                )
            },
        ),
        (
            "Imagenes",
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
                    "is_verified",
                    "is_active",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )


@admin.register(PlaceContactClick)
class PlaceContactClickAdmin(admin.ModelAdmin):
    list_display = ("click_type", "place", "destination", "ip_address", "created_at")
    list_filter = ("click_type", "destination", "created_at")
    search_fields = ("place__name", "destination__name", "ip_address", "user_agent")
    readonly_fields = (
        "id",
        "place",
        "destination",
        "click_type",
        "ip_address",
        "user_agent",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
