from decimal import Decimal, InvalidOperation
from urllib.parse import quote

from django.conf import settings


def google_places_is_configured():
    return bool(
        getattr(settings, "GOOGLE_PLACES_ENABLED", False)
        and getattr(settings, "GOOGLE_PLACES_API_KEY", "")
    )


def build_google_maps_place_url(place_id):
    cleaned_place_id = (place_id or "").strip()
    if not cleaned_place_id:
        return ""

    return (
        "https://www.google.com/maps/place/"
        f"?q=place_id:{quote(cleaned_place_id, safe='')}"
    )


def normalize_google_rating(value):
    if value in (None, ""):
        return None

    try:
        rating = Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError):
        return None

    if rating < Decimal("0") or rating > Decimal("5"):
        return None

    return rating


def can_sync_google_place(place):
    return bool(
        getattr(place, "google_sync_enabled", False)
        and getattr(place, "google_place_id", "")
        and google_places_is_configured()
    )
