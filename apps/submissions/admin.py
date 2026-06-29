from django.contrib import admin
from django.contrib import messages
from django.core.exceptions import ValidationError

from .models import BusinessSubmission
from .services import convert_submission_to_place


@admin.action(description="Marcar como en revision")
def mark_in_review(modeladmin, request, queryset):
    queryset.update(status=BusinessSubmission.Status.IN_REVIEW)


@admin.action(description="Marcar como aprobada")
def mark_approved(modeladmin, request, queryset):
    queryset.update(status=BusinessSubmission.Status.APPROVED)


@admin.action(description="Marcar como rechazada")
def mark_rejected(modeladmin, request, queryset):
    queryset.update(status=BusinessSubmission.Status.REJECTED)


@admin.action(description="Marcar como convertida")
def mark_converted(modeladmin, request, queryset):
    queryset.update(status=BusinessSubmission.Status.CONVERTED)


@admin.action(description="Convertir solicitudes seleccionadas en lugares")
def convert_selected_to_places(modeladmin, request, queryset):
    converted_count = 0
    error_count = 0

    for submission in queryset.select_related("destination", "category", "converted_place"):
        try:
            convert_submission_to_place(submission)
            converted_count += 1
        except ValidationError:
            error_count += 1

    if converted_count:
        modeladmin.message_user(
            request,
            f"{converted_count} solicitud(es) convertida(s) en lugar inactivo.",
            level=messages.SUCCESS,
        )
    if error_count:
        modeladmin.message_user(
            request,
            (
                f"{error_count} solicitud(es) no se pudieron convertir porque ya "
                "estaban convertidas o tienen datos incompletos."
            ),
            level=messages.WARNING,
        )


@admin.register(BusinessSubmission)
class BusinessSubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "business_name",
        "destination",
        "submission_type",
        "category",
        "status",
        "converted_place",
        "created_at",
    )
    list_filter = (
        "status",
        "submission_type",
        "destination",
        "category",
        "created_at",
    )
    search_fields = (
        "business_name",
        "contact_person",
        "phone",
        "whatsapp_number",
        "email",
        "address",
        "neighborhood_or_sector",
        "description",
    )
    readonly_fields = (
        "source_url",
        "ip_address",
        "user_agent",
        "converted_place",
        "created_at",
        "updated_at",
    )
    actions = (
        mark_in_review,
        mark_approved,
        mark_rejected,
        convert_selected_to_places,
    )
    fieldsets = (
        (
            "Estado de revision",
            {
                "fields": (
                    "status",
                    "converted_place",
                    "admin_notes",
                )
            },
        ),
        (
            "Destino y clasificacion",
            {
                "fields": (
                    "destination",
                    "submission_type",
                    "category",
                )
            },
        ),
        (
            "Informacion del negocio",
            {
                "fields": (
                    "business_name",
                    "short_description",
                    "description",
                    "services_text",
                    "price_range",
                    "opening_hours",
                )
            },
        ),
        (
            "Contacto",
            {
                "fields": (
                    "contact_person",
                    "contact_role",
                    "phone",
                    "whatsapp_number",
                    "email",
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
                )
            },
        ),
        (
            "Redes y sitio web",
            {
                "fields": (
                    "website_url",
                    "instagram_url",
                    "facebook_url",
                )
            },
        ),
        (
            "Auditoria",
            {
                "fields": (
                    "source_url",
                    "ip_address",
                    "user_agent",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
