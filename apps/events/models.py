import re
from datetime import date
from urllib.parse import quote_plus

from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils.text import slugify

from apps.destinations.models import Destination


def event_image_upload_to(instance, filename):
    destination_slug = getattr(instance.destination, "slug", "destino")
    event_slug = instance.slug or slugify(instance.title) or "evento"
    return f"events/{destination_slug}/{event_slug}/{filename}"


class Event(models.Model):
    class Category(models.TextChoices):
        CULTURE = "cultura", "Cultura"
        GASTRONOMY = "gastronomia", "Gastronomía"
        NATURE = "naturaleza", "Naturaleza"
        SPORTS = "deporte", "Deporte"
        MUSIC = "musica", "Música"
        FAIR = "feria", "Feria"
        FAMILY = "familia", "Familia"
        LOCAL_COMMERCE = "comercio-local", "Comercio local"
        OTHER = "otro", "Otro"

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="events",
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True)
    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    location_name = models.CharField(max_length=180, blank=True)
    address = models.CharField(max_length=240, blank=True)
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
    cover_image = models.ImageField(upload_to=event_image_upload_to, blank=True, null=True)
    category = models.CharField(
        max_length=40,
        choices=Category.choices,
        default=Category.OTHER,
    )
    organizer_name = models.CharField(max_length=180, blank=True)
    contact_phone = models.CharField(max_length=40, blank=True)
    contact_whatsapp = models.CharField(max_length=40, blank=True)
    contact_email = models.EmailField(blank=True)
    website_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_date", "start_time", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["destination", "slug"],
                name="unique_event_slug_per_destination",
            )
        ]
        indexes = [
            models.Index(fields=["destination", "slug"]),
            models.Index(fields=["destination", "start_date"]),
            models.Index(fields=["is_active", "is_featured"]),
        ]
        verbose_name = "Event"
        verbose_name_plural = "Events"

    def __str__(self):
        return f"{self.title} — {self.destination.name}"

    def clean(self):
        super().clean()
        if self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "La fecha final no puede ser anterior a la fecha inicial."})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        self._sync_location()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(self.title) or "evento"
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

    def get_absolute_url(self):
        return reverse(
            "events:event_detail",
            kwargs={
                "destination_slug": self.destination.slug,
                "event_slug": self.slug,
            },
        )

    def is_upcoming(self):
        comparison_date = self.end_date or self.start_date
        return comparison_date >= date.today()

    def get_whatsapp_url(self):
        if not self.contact_whatsapp:
            return ""

        number = re.sub(r"[\s()+-]", "", self.contact_whatsapp)
        return f"https://wa.me/{number}" if number else ""

    def get_google_maps_url(self):
        if self.latitude is not None and self.longitude is not None:
            return f"https://www.google.com/maps?q={self.latitude},{self.longitude}"

        if self.address or self.location_name:
            query = ", ".join(
                value
                for value in (
                    self.location_name,
                    self.address,
                    self.destination.name,
                    self.destination.department,
                    self.destination.country,
                )
                if value
            )
            return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"

        return ""
