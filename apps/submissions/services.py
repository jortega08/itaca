from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.places.models import Place

from .models import BusinessSubmission


def convert_submission_to_place(submission):
    """Create an inactive Place from a reviewed public submission."""
    _validate_submission_can_convert(submission)

    with transaction.atomic():
        place = Place.objects.create(
            destination=submission.destination,
            name=submission.business_name,
            category=submission.category,
            short_description=submission.short_description,
            description=_build_place_description(submission),
            address=submission.address,
            neighborhood_or_sector=submission.neighborhood_or_sector,
            phone=submission.phone,
            whatsapp_number=submission.whatsapp_number,
            email=submission.email,
            website_url=submission.website_url,
            instagram_url=submission.instagram_url,
            facebook_url=submission.facebook_url,
            price_range=submission.price_range,
            opening_hours=submission.opening_hours,
            latitude=submission.latitude,
            longitude=submission.longitude,
            is_active=False,
            is_verified=False,
            is_featured=False,
        )
        submission.converted_place = place
        submission.status = BusinessSubmission.Status.CONVERTED
        submission.admin_notes = _append_conversion_note(submission.admin_notes, place)
        submission.save(
            update_fields=(
                "converted_place",
                "status",
                "admin_notes",
                "updated_at",
            )
        )

    return place


def _validate_submission_can_convert(submission):
    errors = []

    if submission.converted_place_id or submission.status == BusinessSubmission.Status.CONVERTED:
        errors.append("La solicitud ya fue convertida.")
    if not submission.destination_id:
        errors.append("La solicitud debe tener un destino.")
    if not submission.category_id:
        errors.append("La solicitud debe tener una categoria.")
    if not submission.business_name:
        errors.append("La solicitud debe tener nombre.")
    if not submission.has_contact_info():
        errors.append("La solicitud debe tener al menos un canal de contacto.")

    if errors:
        raise ValidationError(errors)


def _build_place_description(submission):
    parts = []
    if submission.description:
        parts.append(submission.description)
    if submission.services_text:
        parts.append(f"Servicios indicados por el solicitante:\n{submission.services_text}")

    return "\n\n".join(parts)


def _append_conversion_note(existing_notes, place):
    timestamp = timezone.localtime(timezone.now()).strftime("%Y-%m-%d %H:%M")
    conversion_note = f"Convertida manualmente en Place ID {place.pk} el {timestamp}."

    if existing_notes:
        return f"{existing_notes.rstrip()}\n\n{conversion_note}"

    return conversion_note
