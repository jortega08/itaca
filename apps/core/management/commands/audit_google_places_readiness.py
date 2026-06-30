from django.core.management.base import BaseCommand

from apps.places.google_places import google_places_is_configured
from apps.places.models import Place


class Command(BaseCommand):
    help = "Audita la preparacion de lugares para una futura integracion con Google Places."

    def handle(self, *args, **options):
        active_places = Place.objects.filter(is_active=True, destination__is_active=True)
        configured = "si" if google_places_is_configured() else "no"

        lines = [
            "Preparacion Google Places",
            f"Total de lugares activos: {active_places.count()}",
            f"Lugares con google_place_id: {active_places.exclude(google_place_id='').count()}",
            (
                "Lugares con google_sync_enabled=True: "
                f"{active_places.filter(google_sync_enabled=True).count()}"
            ),
            (
                "Lugares habilitados pero sin google_place_id: "
                f"{active_places.filter(google_sync_enabled=True, google_place_id='').count()}"
            ),
            (
                "Lugares con google_rating manual: "
                f"{active_places.filter(google_rating__isnull=False).count()}"
            ),
            f"Google Places configurado: {configured}",
        ]

        for line in lines:
            self.stdout.write(line)
