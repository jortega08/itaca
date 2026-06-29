import re
from urllib.parse import quote_plus

from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils.text import slugify

from apps.destinations.models import Destination
from apps.places.models import Place


def experience_image_upload_to(instance, filename):
    destination_slug = getattr(instance.destination, "slug", "destino")
    experience_slug = instance.slug or slugify(instance.title) or "experiencia"
    return f"experiences/{destination_slug}/{experience_slug}/{filename}"


class Experience(models.Model):
    class ExperienceType(models.TextChoices):
        GASTRONOMY = "gastronomia", "Gastronomia"
        NATURE = "naturaleza", "Naturaleza"
        CULTURE = "cultura", "Cultura"
        ADVENTURE = "aventura", "Aventura"
        FAMILY = "familiar", "Familiar"
        RURAL = "rural", "Rural"
        WELLNESS = "bienestar", "Bienestar"
        EDUCATIONAL = "educativa", "Educativa"
        PHOTOGRAPHIC = "fotografica", "Fotografica"
        OTHER = "otro", "Otro"

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="experiences",
    )
    place = models.ForeignKey(
        Place,
        on_delete=models.SET_NULL,
        related_name="experiences",
        blank=True,
        null=True,
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True)
    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    experience_type = models.CharField(
        max_length=40,
        choices=ExperienceType.choices,
        default=ExperienceType.OTHER,
    )
    duration = models.CharField(max_length=80, blank=True)
    recommended_for = models.CharField(max_length=220, blank=True)
    price_reference = models.CharField(max_length=100, blank=True)
    requirements = models.TextField(blank=True)
    includes = models.TextField(blank=True)
    not_includes = models.TextField(blank=True)
    meeting_point = models.CharField(max_length=240, blank=True)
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
    cover_image = models.ImageField(
        upload_to=experience_image_upload_to,
        blank=True,
        null=True,
    )
    contact_name = models.CharField(max_length=180, blank=True)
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
        ordering = ["destination__name", "-is_featured", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["destination", "slug"],
                name="unique_experience_slug_per_destination",
            )
        ]
        indexes = [
            models.Index(fields=["destination", "slug"]),
            models.Index(fields=["is_active", "is_featured"]),
        ]
        verbose_name = "Experience"
        verbose_name_plural = "Experiences"

    def __str__(self):
        return f"{self.title} — {self.destination.name}"

    def clean(self):
        super().clean()
        if self.place_id and self.destination_id:
            if self.place.destination_id != self.destination_id:
                raise ValidationError(
                    {"place": "El lugar debe pertenecer al mismo destino de la experiencia."}
                )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        self._sync_location()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(self.title) or "experiencia"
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
            "experiences:experience_detail",
            kwargs={
                "destination_slug": self.destination.slug,
                "experience_slug": self.slug,
            },
        )

    def get_whatsapp_url(self):
        if not self.contact_whatsapp:
            return ""

        number = re.sub(r"[\s()+-]", "", self.contact_whatsapp)
        return f"https://wa.me/{number}" if number else ""

    def get_google_maps_url(self):
        if self.latitude is not None and self.longitude is not None:
            return f"https://www.google.com/maps?q={self.latitude},{self.longitude}"

        if self.meeting_point:
            query = ", ".join(
                value
                for value in (
                    self.meeting_point,
                    self.destination.name,
                    self.destination.department,
                    self.destination.country,
                )
                if value
            )
            return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"

        return ""
