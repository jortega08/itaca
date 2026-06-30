import logging

from .models import PlaceLandingEvent


logger = logging.getLogger(__name__)


def track_landing_event(request, place, event_type):
    try:
        PlaceLandingEvent.objects.create(
            place=place,
            destination=place.destination,
            event_type=event_type,
            source_path=request.get_full_path()[:500],
            referrer=request.META.get("HTTP_REFERER", ""),
            ip_address=_get_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )
    except Exception:
        logger.exception("Could not track landing event for place_id=%s", place.pk)


def _get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded_for:
        return forwarded_for.split(",", 1)[0].strip()

    return request.META.get("REMOTE_ADDR")
