from django.contrib import admin

from .models import (
    Category,
    Place,
    PlaceContactClick,
    PlaceExternalReviewSource,
    PlaceHighlight,
    PlaceImage,
    PlaceLandingEvent,
    Service,
)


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


class PlaceHighlightInline(admin.TabularInline):
    model = PlaceHighlight
    extra = 1
    fields = ("title", "description", "icon_name", "order", "is_active")
    ordering = ("order", "created_at")


class PlaceExternalReviewSourceInline(admin.StackedInline):
    model = PlaceExternalReviewSource
    extra = 1
    ordering = ("order", "platform")
    verbose_name_plural = "Fuentes externas de reputación"
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "platform",
                    "profile_url",
                    "external_place_id",
                    "rating",
                    "review_count",
                    "summary",
                    "last_synced_at",
                    "is_active",
                    "order",
                ),
                "description": (
                    "Las fuentes externas de reseñas deben registrarse manualmente "
                    "o mediante APIs oficiales. No copiar reseñas completas sin autorización."
                ),
            },
        ),
    )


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
    inlines = (PlaceImageInline, PlaceHighlightInline, PlaceExternalReviewSourceInline)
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
            "Landing comercial",
            {
                "fields": (
                    "landing_headline",
                    "landing_subheadline",
                    "landing_intro",
                    "promo_text",
                    "featured_message",
                )
            },
        ),
        (
            "Identidad visual del negocio",
            {
                "fields": (
                    "business_logo",
                    "hero_image",
                    "brand_primary_color",
                    "brand_secondary_color",
                    "brand_accent_color",
                ),
                "description": "Usa colores en formato hexadecimal, por ejemplo #2F684F.",
            },
        ),
        (
            "CTA y enlaces comerciales",
            {
                "fields": (
                    "main_cta_label",
                    "main_cta_type",
                    "menu_url",
                    "video_url",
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


@admin.register(PlaceHighlight)
class PlaceHighlightAdmin(admin.ModelAdmin):
    list_display = ("title", "place", "order", "is_active", "updated_at")
    list_filter = ("is_active", "place__destination")
    search_fields = ("title", "description", "place__name")
    ordering = ("place", "order", "created_at")


@admin.register(PlaceExternalReviewSource)
class PlaceExternalReviewSourceAdmin(admin.ModelAdmin):
    list_display = (
        "platform",
        "place",
        "rating",
        "review_count",
        "is_active",
        "order",
        "updated_at",
    )
    list_filter = ("platform", "is_active", "place__destination")
    search_fields = (
        "place__name",
        "profile_url",
        "external_place_id",
        "summary",
    )
    ordering = ("place", "order", "platform")
    fieldsets = (
        (
            "Fuente externa",
            {
                "fields": (
                    "place",
                    "platform",
                    "profile_url",
                    "external_place_id",
                )
            },
        ),
        (
            "Métricas agregadas permitidas",
            {
                "fields": (
                    "rating",
                    "review_count",
                    "summary",
                    "last_synced_at",
                ),
                "description": (
                    "Registrar enlaces, métricas agregadas y resúmenes permitidos. "
                    "No hacer scraping ni copiar reseñas completas sin autorización."
                ),
            },
        ),
        (
            "Estado",
            {
                "fields": (
                    "is_active",
                    "order",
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


@admin.register(PlaceLandingEvent)
class PlaceLandingEventAdmin(admin.ModelAdmin):
    list_display = ("place", "destination", "event_type", "created_at")
    list_filter = ("event_type", "destination", "created_at")
    search_fields = (
        "place__name",
        "destination__name",
        "source_path",
        "referrer",
        "user_agent",
    )
    readonly_fields = (
        "place",
        "destination",
        "event_type",
        "source_path",
        "referrer",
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
