from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from apps.destinations.models import Destination
from apps.places.models import Place


def route_image_upload_to(instance, filename):
    destination_slug = getattr(instance.destination, "slug", "destino")
    route_slug = instance.slug or slugify(instance.title) or "ruta"
    return f"routes/{destination_slug}/{route_slug}/{filename}"


class Route(models.Model):
    class RouteType(models.TextChoices):
        GASTRONOMIC = "gastronomica", "Gastronómica"
        FAMILY = "familiar", "Familiar"
        NATURE = "naturaleza", "Naturaleza"
        CULTURAL = "cultural", "Cultural"
        ROMANTIC = "romantica", "Romántica"
        ADVENTURE = "aventura", "Aventura"
        DAY_TRIP = "pasadia", "Pasadía"
        WEEKEND = "fin-de-semana", "Fin de semana"
        NIGHT = "nocturna", "Nocturna"
        GENERAL = "general", "General"

    class Difficulty(models.TextChoices):
        LOW = "baja", "Baja"
        MEDIUM = "media", "Media"
        HIGH = "alta", "Alta"

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="routes",
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True)
    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    route_type = models.CharField(
        max_length=40,
        choices=RouteType.choices,
        default=RouteType.GENERAL,
    )
    duration = models.CharField(max_length=80, blank=True)
    difficulty = models.CharField(
        max_length=20,
        choices=Difficulty.choices,
        default=Difficulty.LOW,
        blank=True,
    )
    recommended_for = models.CharField(max_length=220, blank=True)
    cover_image = models.ImageField(upload_to=route_image_upload_to, blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["destination__name", "-is_featured", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["destination", "slug"],
                name="unique_route_slug_per_destination",
            )
        ]
        indexes = [
            models.Index(fields=["destination", "slug"]),
            models.Index(fields=["is_active", "is_featured"]),
        ]
        verbose_name = "Route"
        verbose_name_plural = "Routes"

    def __str__(self):
        return f"{self.title} — {self.destination.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(self.title) or "ruta"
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

    def get_absolute_url(self):
        return reverse(
            "routes:route_detail",
            kwargs={
                "destination_slug": self.destination.slug,
                "route_slug": self.slug,
            },
        )


class RouteStop(models.Model):
    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name="stops",
    )
    place = models.ForeignKey(
        Place,
        on_delete=models.SET_NULL,
        related_name="route_stops",
        blank=True,
        null=True,
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=1)
    estimated_time = models.CharField(max_length=80, blank=True)
    tips = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["route", "order"]
        constraints = [
            models.UniqueConstraint(
                fields=["route", "order"],
                name="unique_route_stop_order_per_route",
            )
        ]
        verbose_name = "Route stop"
        verbose_name_plural = "Route stops"

    def __str__(self):
        return f"{self.order}. {self.title} — {self.route.title}"

    def clean(self):
        super().clean()
        if self.place_id and self.route_id:
            if self.place.destination_id != self.route.destination_id:
                raise ValidationError(
                    {"place": "El lugar debe pertenecer al mismo destino de la ruta."}
                )
