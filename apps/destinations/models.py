from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.core.validators import RegexValidator
from django.urls import reverse
from django.utils.text import slugify


hex_color_validator = RegexValidator(
    regex=r"^#(?:[0-9a-fA-F]{3}){1,2}$",
    message="Use a valid HEX color, for example #1F6F43.",
)


def destination_image_upload_to(instance, filename):
    slug = instance.slug or slugify(f"{instance.name} {instance.department}") or "destino"
    return f"destinations/{slug}/{filename}"


class Destination(models.Model):
    class Region(models.TextChoices):
        ANDEAN = "andina", "Región Andina"
        CARIBBEAN = "caribe", "Región Caribe"
        PACIFIC = "pacifica", "Región Pacífica"
        ORINOQUIA = "orinoquia", "Orinoquía"
        AMAZON = "amazonia", "Amazonía"
        INSULAR = "insular", "Región Insular"

    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=190, unique=True, blank=True)
    department = models.CharField(max_length=120)
    region = models.CharField(max_length=20, choices=Region.choices, blank=True)
    country = models.CharField(max_length=80, default="Colombia")
    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    history_summary = models.TextField(blank=True)
    cultural_identity = models.TextField(blank=True)
    tourism_slogan = models.CharField(max_length=180, blank=True)
    visual_theme = models.TextField(blank=True)
    primary_color = models.CharField(
        max_length=7,
        default="#1F6F43",
        validators=[hex_color_validator],
    )
    secondary_color = models.CharField(
        max_length=7,
        default="#E6B85C",
        validators=[hex_color_validator],
    )
    accent_color = models.CharField(
        max_length=7,
        default="#2F80ED",
        validators=[hex_color_validator],
    )
    hero_image = models.ImageField(
        upload_to=destination_image_upload_to,
        blank=True,
        null=True,
    )
    cover_image = models.ImageField(
        upload_to=destination_image_upload_to,
        blank=True,
        null=True,
    )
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
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "department"]
        verbose_name = "Destination"
        verbose_name_plural = "Destinations"

    def __str__(self):
        return f"{self.name}, {self.department}"

    def get_absolute_url(self):
        return reverse("destinations:destination_detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        self._sync_location()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(f"{self.name} {self.department}") or slugify(self.name) or "destino"
        slug = base_slug
        suffix = 2
        queryset = type(self).objects.all()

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
