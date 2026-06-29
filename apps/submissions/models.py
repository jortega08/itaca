from django.core.exceptions import ValidationError
from django.db import models

from apps.destinations.models import Destination
from apps.places.models import Category


class BusinessSubmission(models.Model):
    class SubmissionType(models.TextChoices):
        RESTAURANT = "restaurante", "Restaurante"
        HOTEL = "hotel", "Hotel"
        CABIN = "cabana", "Cabana"
        GLAMPING = "glamping", "Glamping"
        POOL_DAY_PASS = "piscina-o-pasadia", "Piscina o pasadia"
        COFFEE_SHOP = "cafeteria", "Cafeteria"
        BAR = "bar", "Bar"
        TOURIST_PLACE = "lugar-turistico", "Lugar turistico"
        EXPERIENCE = "experiencia", "Experiencia"
        EVENT = "evento", "Evento"
        TOURISM_SERVICE = "servicio-turistico", "Servicio turistico"
        OTHER = "otro", "Otro"

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        IN_REVIEW = "in_review", "En revision"
        APPROVED = "approved", "Aprobada"
        REJECTED = "rejected", "Rechazada"
        CONVERTED = "converted", "Convertida en lugar"

    destination = models.ForeignKey(
        Destination,
        on_delete=models.SET_NULL,
        related_name="business_submissions",
        blank=True,
        null=True,
    )
    business_name = models.CharField(max_length=180)
    submission_type = models.CharField(
        max_length=40,
        choices=SubmissionType.choices,
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name="business_submissions",
        blank=True,
        null=True,
    )
    converted_place = models.ForeignKey(
        "places.Place",
        on_delete=models.SET_NULL,
        related_name="source_submissions",
        blank=True,
        null=True,
    )
    contact_person = models.CharField(max_length=160)
    contact_role = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    whatsapp_number = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=240, blank=True)
    neighborhood_or_sector = models.CharField(max_length=140, blank=True)
    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    services_text = models.TextField(blank=True)
    price_range = models.CharField(max_length=100, blank=True)
    opening_hours = models.TextField(blank=True)
    website_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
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
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    admin_notes = models.TextField(blank=True)
    source_url = models.URLField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["destination", "status"]),
            models.Index(fields=["submission_type", "status"]),
        ]
        verbose_name = "Business submission"
        verbose_name_plural = "Business submissions"

    def __str__(self):
        return f"{self.business_name} — {self.status}"

    def clean(self):
        super().clean()
        if not self.has_contact_info():
            raise ValidationError(
                "Debes indicar al menos un canal de contacto: telefono, WhatsApp o correo."
            )

    def has_contact_info(self):
        return bool(self.phone or self.whatsapp_number or self.email)
