import re
from urllib.parse import quote_plus

from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.destinations.models import Destination
from apps.places.models import Place


def event_image_upload_to(instance, filename):
    destination_slug = getattr(instance.destination, "slug", "destino")
    event_slug = instance.slug or slugify(instance.title) or "evento"
    return f"events/{destination_slug}/{event_slug}/{filename}"


class EventQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def upcoming(self):
        return self.filter(start_date__gt=timezone.localdate())

    def overlapping(self, start_date, end_date):
        """Return events whose effective date range intersects a window."""
        return self.filter(start_date__lte=end_date).filter(
            Q(end_date__gte=start_date)
            | Q(end_date__isnull=True, start_date__gte=start_date)
        )

    def ongoing(self):
        today = timezone.localdate()
        return self.overlapping(today, today)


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

    class VerificationStatus(models.TextChoices):
        DRAFT = "draft", "Borrador"
        PENDING = "pending", "Pendiente de verificar"
        VERIFIED = "verified", "Información verificada"
        NEEDS_REVIEW = "needs_review", "Requiere revisión"

    class ProgramStatus(models.TextChoices):
        UNKNOWN = "unknown", "Programación no disponible"
        PARTIAL = "partial", "Programación parcial"
        COMPLETE = "complete", "Programación completa"

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="events",
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True)
    subtitle = models.CharField(max_length=220, blank=True)
    short_intro = models.TextField(blank=True)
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
    hero_image = models.ImageField(upload_to=event_image_upload_to, blank=True, null=True)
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
    ticket_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    is_free = models.BooleanField(
        blank=True,
        null=True,
        help_text="Dejar vacío cuando el costo todavía no esté confirmado.",
    )
    practical_info = models.TextField(blank=True)
    accessibility_info = models.TextField(blank=True)
    parking_info = models.TextField(blank=True)
    transport_info = models.TextField(blank=True)
    recommended_for = models.CharField(max_length=220, blank=True)
    source_name = models.CharField(max_length=220, blank=True)
    source_url = models.URLField(blank=True)
    last_verified_at = models.DateTimeField(blank=True, null=True)
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.DRAFT,
    )
    program_status = models.CharField(
        max_length=20,
        choices=ProgramStatus.choices,
        default=ProgramStatus.UNKNOWN,
    )
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = EventQuerySet.as_manager()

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
        return comparison_date >= timezone.localdate()

    def get_temporal_status(self):
        today = timezone.localdate()
        end_date = self.end_date or self.start_date
        if end_date < today:
            return "finished"
        if self.start_date == today:
            return "today"
        if self.start_date < today <= end_date:
            return "ongoing"
        return "upcoming"

    def get_temporal_status_label(self):
        return {
            "upcoming": "Próximamente",
            "today": "Empieza hoy",
            "ongoing": "Está ocurriendo ahora",
            "finished": "Evento finalizado",
        }[self.get_temporal_status()]

    def days_until_start(self):
        return max((self.start_date - timezone.localdate()).days, 0)

    def get_primary_image(self):
        return self.hero_image or self.cover_image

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


class EventSource(models.Model):
    class SourceType(models.TextChoices):
        GOVERNMENT = "government", "Entidad pública"
        ORGANIZER = "organizer", "Organizador oficial"
        INSTITUTION = "institution", "Institución cultural"
        MEDIA = "media", "Medio de comunicación"
        TOURISM_PORTAL = "tourism_portal", "Portal turístico"
        SOCIAL_OFFICIAL = "social_official", "Red social oficial"
        OTHER = "other", "Otra fuente"

    class Scope(models.TextChoices):
        GENERAL = "general", "Información general"
        SCHEDULE = "schedule", "Programación"
        ARTISTS = "artists", "Artistas"
        MOBILITY = "mobility", "Movilidad"
        SECURITY = "security", "Seguridad"
        TICKETS = "tickets", "Entradas"
        PRACTICAL = "practical", "Información práctica"
        ROUTE = "route", "Ruta"
        OTHER = "other", "Otro alcance"

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="sources")
    title = models.CharField(max_length=220)
    publisher = models.CharField(max_length=180)
    url = models.URLField(max_length=500)
    source_type = models.CharField(
        max_length=24, choices=SourceType.choices, default=SourceType.OTHER
    )
    scope = models.CharField(max_length=20, choices=Scope.choices, default=Scope.GENERAL)
    is_official = models.BooleanField(default=False)
    is_primary = models.BooleanField(default=False)
    published_at = models.DateTimeField(blank=True, null=True)
    checked_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_primary", "-is_official", "publisher", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "url"], name="unique_event_source_url"
            )
        ]
        indexes = [models.Index(fields=["event", "is_official", "is_primary"])]
        verbose_name = "Fuente del evento"
        verbose_name_plural = "Fuentes del evento"

    def __str__(self):
        return f"{self.publisher} — {self.event.title}"


class EventDay(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="program_days",
    )
    date = models.DateField()
    title = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "order"]
        indexes = [models.Index(fields=["event", "is_active", "date", "order"])]
        verbose_name = "Event day"
        verbose_name_plural = "Event days"

    def __str__(self):
        return self.title or self.date.strftime("%d/%m/%Y")

    def clean(self):
        super().clean()
        if not self.event_id or not self.date:
            return
        event_end = self.event.end_date or self.event.start_date
        if not self.event.start_date <= self.date <= event_end:
            raise ValidationError(
                {"date": "La fecha del día debe estar dentro del rango del evento."}
            )


class EventProgramItem(models.Model):
    class Category(models.TextChoices):
        CULTURAL = "cultural", "Cultural"
        MUSIC = "music", "Música"
        GASTRONOMY = "gastronomy", "Gastronomía"
        PARADE = "parade", "Desfile"
        SPORTS = "sports", "Deportes"
        FAMILY = "family", "Familiar"
        ACADEMIC = "academic", "Académica"
        RELIGIOUS = "religious", "Religiosa"
        NIGHTLIFE = "nightlife", "Vida nocturna"
        OTHER = "other", "Otra"

    event_day = models.ForeignKey(
        EventDay,
        on_delete=models.CASCADE,
        related_name="program_items",
    )
    slug = models.SlugField(max_length=200, blank=True)
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    venue_name = models.CharField(max_length=180, blank=True)
    start_point = models.CharField(max_length=220, blank=True)
    end_point = models.CharField(max_length=220, blank=True)
    route_summary = models.TextField(blank=True)
    route_notes = models.TextField(blank=True)
    has_detail_page = models.BooleanField(default=False)
    route_geometry = models.LineStringField(srid=4326, blank=True, null=True)
    start_location = models.PointField(srid=4326, blank=True, null=True)
    end_location = models.PointField(srid=4326, blank=True, null=True)
    route_distance_km = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        blank=True,
        null=True,
    )
    address = models.CharField(max_length=240, blank=True)
    location = models.PointField(srid=4326, blank=True, null=True)
    place = models.ForeignKey(
        Place,
        on_delete=models.SET_NULL,
        related_name="event_program_items",
        blank=True,
        null=True,
    )
    external_map_url = models.URLField(blank=True)
    performer = models.CharField(max_length=180, blank=True)
    category = models.CharField(
        max_length=24,
        choices=Category.choices,
        default=Category.OTHER,
    )
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["event_day__date", "start_time", "order", "title"]
        indexes = [
            models.Index(fields=["event_day", "is_active", "start_time", "order"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["event_day", "slug"],
                condition=~Q(slug=""),
                name="unique_program_item_slug_per_day",
            )
        ]
        verbose_name = "Event program item"
        verbose_name_plural = "Event program items"

    def __str__(self):
        return f"{self.title} — {self.event_day}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(self.title) or "actividad"
        slug = base_slug
        suffix = 2
        queryset = type(self).objects.filter(event_day_id=self.event_day_id)
        if self.pk:
            queryset = queryset.exclude(pk=self.pk)
        while queryset.filter(slug=slug).exists():
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        return slug

    def clean(self):
        super().clean()
        if self.place_id and self.event_day_id:
            if self.place.destination_id != self.event_day.event.destination_id:
                raise ValidationError(
                    {"place": "El lugar debe pertenecer al mismo destino del evento."}
                )

    def get_venue_display(self):
        return self.place.name if self.place_id else self.venue_name

    def get_route_distance_display(self):
        if self.route_distance_km is None:
            return ""
        return format(self.route_distance_km.normalize(), "f").replace(".", ",")

    def get_absolute_url(self):
        event = self.event_day.event
        if self.has_detail_page and self.slug:
            return reverse(
                "events:event_program_item_detail",
                kwargs={
                    "destination_slug": event.destination.slug,
                    "event_slug": event.slug,
                    "activity_slug": self.slug,
                },
            )
        return event.get_absolute_url()

    def get_google_maps_url(self):
        if self.external_map_url:
            return self.external_map_url
        if self.place_id:
            return self.place.get_google_maps_url()
        if self.location:
            return f"https://www.google.com/maps?q={self.location.y},{self.location.x}"
        if self.address or self.venue_name:
            event = self.event_day.event
            query = ", ".join(
                value
                for value in (
                    self.venue_name,
                    self.address,
                    event.destination.name,
                    event.destination.department,
                    event.destination.country,
                )
                if value
            )
            return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"
        return ""


class EventProgramPoint(models.Model):
    class PointType(models.TextChoices):
        START = "start", "Salida"
        FINISH = "finish", "Llegada"
        WATER = "water", "Hidratación / Bebedero"
        HEALTH = "health", "Punto de salud"
        SECURITY = "security", "Seguridad"
        PARKING = "parking", "Parqueadero"
        BATHROOM = "bathroom", "Baños"
        STAGE = "stage", "Tarima"
        FOOD = "food", "Zona gastronómica"
        MEETING = "meeting", "Punto de encuentro"
        INFORMATION = "information", "Información"
        OTHER = "other", "Otro"

    program_item = models.ForeignKey(
        EventProgramItem,
        on_delete=models.CASCADE,
        related_name="route_points",
    )
    name = models.CharField(max_length=180)
    point_type = models.CharField(
        max_length=20,
        choices=PointType.choices,
        default=PointType.OTHER,
    )
    description = models.TextField(blank=True)
    location = models.PointField(srid=4326)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]
        indexes = [
            models.Index(fields=["program_item", "is_active", "order"]),
        ]
        verbose_name = "Punto del recorrido"
        verbose_name_plural = "Puntos del recorrido"

    def __str__(self):
        return f"{self.name} — {self.program_item.title}"
