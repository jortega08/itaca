from datetime import timedelta

from django.utils import timezone


def get_current_or_next_weekend_window(reference_date=None):
    """Return the Friday-to-Sunday window containing or following a date."""
    reference_date = reference_date or timezone.localdate()
    weekday = reference_date.weekday()
    if weekday >= 4:
        weekend_start = reference_date - timedelta(days=weekday - 4)
    else:
        weekend_start = reference_date + timedelta(days=4 - weekday)
    return weekend_start, weekend_start + timedelta(days=2)
