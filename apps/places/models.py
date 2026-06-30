import re
from urllib.parse import quote_plus

from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.core.validators import RegexValidator
from django.urls import reverse
from django.utils.text import slugify

from apps.destinations.models import Destination


hex_color_validator = RegexValidator(
    regex=r"^#(?:[0-9a-fA-F]{3}){1,2}$",
    message="Use a valid HEX color, for example #1F6F43.",
)


def place_image_upload_to(instance, filename):
    place = getattr(instance, "place", instance)
    destination_slug = getattr(place.destination, "slug", "destino")
    place_slug = place.slug or slugify(place.name) or "lugar"
    return f"places/{destination_slug}/{place_slug}/{filename}"


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon_name = models.CharField(max_length=80, blank=True)
    color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        return _generate_unique_slug(self, self.name, "categoria")


class Service(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    icon_name = models.CharField(max_length=80, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        return _generate_unique_slug(self, self.name, "servicio")


class Place(models.Model):
    class MainCtaType(models.TextChoices):
        WHATSAPP = "whatsapp", "WhatsApp"
        PHONE = "phone", "Llamar"
        MAP = "map", "Como llegar"
        WEBSITE = "website", "Sitio web"
        INSTAGRAM = "instagram", "Instagram"
        FACEBOOK = "facebook", "Facebook"
        MENU = "menu", "Ver menu"

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="places",
    )
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=190, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="places",
    )
    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=240, blank=True)
    neighborhood_or_sector = models.CharField(max_length=140, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    whatsapp_number = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    website_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    price_range = models.CharField(max_length=80, blank=True)
    opening_hours = models.TextField(blank=True)
    services = models.ManyToManyField(Service, related_name="places", blank=True)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
    )
    location = models.PointField(srid=4326, blank=True, null=True)
    cover_image = models.ImageField(upload_to=place_image_upload_to, blank=True, null=True)
    business_logo = models.ImageField(upload_to=place_image_upload_to, blank=True, null=True)
    landing_headline = models.CharField(max_length=180, blank=True)
    landing_subheadline = models.CharField(max_length=280, blank=True)
    landing_intro = models.TextField(blank=True)
    brand_primary_color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
    )
    brand_secondary_color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
    )
    brand_accent_color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
    )
    hero_image = models.ImageField(upload_to=place_image_upload_to, blank=True, null=True)
    promo_text = models.CharField(max_length=240, blank=True)
    main_cta_label = models.CharField(max_length=80, blank=True)
    main_cta_type = models.CharField(
        max_length=20,
        choices=MainCtaType.choices,
        blank=True,
    )
    menu_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)
    featured_message = models.TextField(blank=True)
    google_place_id = models.CharField(max_length=255, blank=True)
    google_maps_url = models.URLField(blank=True)
    google_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        blank=True,
        null=True,
    )
    google_review_count = models.PositiveIntegerField(blank=True, null=True)
    google_last_synced_at = models.DateTimeField(blank=True, null=True)
    google_sync_enabled = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["destination__name", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["destination", "slug"],
                name="unique_place_slug_per_destination",
            )
        ]
        indexes = [
            models.Index(fields=["destination", "slug"]),
            models.Index(fields=["is_active", "is_featured"]),
        ]
        verbose_name = "Place"
        verbose_name_plural = "Places"

    def __str__(self):
        return f"{self.name} — {self.destination.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        self._sync_location()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(self.name) or "lugar"
        slug = base_slug
        suffix = 2
        queryset = type(self).objects.all()

        if self.destination_id:
            queryset = queryset.filter(destination_id=self.destination_id)
        if self.pk:
            queryset = queryset.exclude(pk=self.pk)

        while queryset.filter(slug=slug).exists():
            slug = f"{base_slug}-{suffix}"
            suffix += 1

        return slug

    def _sync_location(self):
        if self.latitude is not None and self.longitude is not None:
            self.location = Point(float(self.longitude), float(self.latitude), srid=4326)
            return

        self.location = None

    def get_whatsapp_url(self):
        if not self.whatsapp_number:
            return ""

        number = re.sub(r"[\s()+-]", "", self.whatsapp_number)
        return f"https://wa.me/{number}" if number else ""

    def get_google_maps_url(self):
        if self.latitude is not None and self.longitude is not None:
            return f"https://www.google.com/maps?q={self.latitude},{self.longitude}"

        if self.address:
            query = f"{self.address}, {self.destination.name}, {self.destination.department}, {self.destination.country}"
            return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"

        return ""

    def get_absolute_url(self):
        return reverse(
            "places:place_detail",
            kwargs={
                "destination_slug": self.destination.slug,
                "place_slug": self.slug,
            },
        )


class PlaceHighlight(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="highlights")
    title = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    icon_name = models.CharField(max_length=80, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "created_at"]
        verbose_name = "Place highlight"
        verbose_name_plural = "Place highlights"

    def __str__(self):
        return f"{self.title} — {self.place.name}"


class PlaceExternalReviewSource(models.Model):
    """
    Centralizes external reputation links and aggregate metrics.

    Do not use this model for unauthorized scraping or copying full external reviews.
    Store only manual data, public profile links, or data obtained through official APIs
    or permitted agreements.
    """

    class Platform(models.TextChoices):
        GOOGLE = "google", "Google Maps"
        BOOKING = "booking", "Booking.com"
        TRIPADVISOR = "tripadvisor", "Tripadvisor"
        FACEBOOK = "facebook", "Facebook"
        INSTAGRAM = "instagram", "Instagram"
        AIRBNB = "airbnb", "Airbnb"
        EXPEDIA = "expedia", "Expedia"
        WEBSITE = "website", "Sitio web"
        OTHER = "other", "Otro"

    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name="external_review_sources",
    )
    platform = models.CharField(max_length=20, choices=Platform.choices)
    external_place_id = models.CharField(
        max_length=160,
        blank=True,
        help_text="Optional ID for future official API integrations.",
    )
    profile_url = models.URLField()
    rating = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Optional aggregate rating. Do not assume a single scale across platforms.",
    )
    review_count = models.PositiveIntegerField(blank=True, null=True)
    summary = models.TextField(
        blank=True,
        help_text=(
            "Use a short manual/editorial summary. Do not copy full external reviews "
            "without authorization."
        ),
    )
    last_synced_at = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "platform"]
        indexes = [
            models.Index(fields=["place", "is_active", "order"]),
        ]
        verbose_name = "Place external review source"
        verbose_name_plural = "Place external review sources"

    def __str__(self):
        return f"{self.get_platform_display()} — {self.place.name}"


class PlaceImage(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to=place_image_upload_to)
    alt_text = models.CharField(max_length=180, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "created_at"]
        verbose_name = "Place image"
        verbose_name_plural = "Place images"

    def __str__(self):
        return f"Imagen de {self.place.name}"


class PlaceContactClick(models.Model):
    class ClickType(models.TextChoices):
        WHATSAPP = "whatsapp", "WhatsApp"
        PHONE = "phone", "Telefono"
        MAP = "map", "Mapa"
        WEBSITE = "website", "Sitio web"
        INSTAGRAM = "instagram", "Instagram"
        FACEBOOK = "facebook", "Facebook"

    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="contact_clicks")
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name="place_contact_clicks",
    )
    click_type = models.CharField(max_length=20, choices=ClickType.choices)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["destination", "click_type", "created_at"]),
            models.Index(fields=["place", "click_type", "created_at"]),
        ]
        verbose_name = "Place contact click"
        verbose_name_plural = "Place contact clicks"

    def __str__(self):
        return f"{self.click_type} — {self.place.name} — {self.created_at}"

    def save(self, *args, **kwargs):
        if self.place_id:
            self.destination = self.place.destination
        super().save(*args, **kwargs)


class PlaceLandingEvent(models.Model):
    class EventType(models.TextChoices):
        LANDING_VIEW = "landing_view", "Vista de landing"
        PROMOTION_KIT_VIEW = "promotion_kit_view", "Vista de kit promocional"
        QR_VIEW = "qr_view", "Visualización de QR"
        COPY_LINK = "copy_link", "Copia de enlace"
        SHARE_WHATSAPP = "share_whatsapp", "Compartir por WhatsApp"
        SHARE_FACEBOOK = "share_facebook", "Compartir por Facebook"
        SHARE_TWITTER = "share_twitter", "Compartir por X/Twitter"

    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="landing_events")
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name="place_landing_events",
    )
    event_type = models.CharField(max_length=32, choices=EventType.choices)
    source_path = models.CharField(max_length=500, blank=True)
    referrer = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["destination", "event_type", "created_at"]),
            models.Index(fields=["place", "event_type", "created_at"]),
        ]
        verbose_name = "Place landing event"
        verbose_name_plural = "Place landing events"

    def __str__(self):
        return f"{self.event_type} — {self.place.name} — {self.created_at}"

    def save(self, *args, **kwargs):
        if self.place_id:
            self.destination = self.place.destination
        super().save(*args, **kwargs)


def _generate_unique_slug(instance, value, fallback):
    base_slug = slugify(value) or fallback
    slug = base_slug
    suffix = 2
    queryset = type(instance).objects.all()

    if instance.pk:
        queryset = queryset.exclude(pk=instance.pk)

    while queryset.filter(slug=slug).exists():
        slug = f"{base_slug}-{suffix}"
        suffix += 1

    return slug
