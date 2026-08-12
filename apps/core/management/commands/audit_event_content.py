from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from apps.events.models import Event, EventSource


class Command(BaseCommand):
    help = "Audita trazabilidad, programación y frescura del contenido de eventos."

    def handle(self, *args, **options):
        today = timezone.localdate()
        now = timezone.now()
        active = Event.objects.filter(is_active=True).annotate(
            has_source=Exists(EventSource.objects.filter(event=OuterRef("pk"))),
            has_official_source=Exists(
                EventSource.objects.filter(event=OuterRef("pk"), is_official=True)
            ),
        )
        future_or_active = active.filter(Q(end_date__gte=today) | Q(end_date__isnull=True, start_date__gte=today))
        upcoming_without_program = future_or_active.filter(
            program_status=Event.ProgramStatus.UNKNOWN,
            start_date__lte=today + timedelta(days=30),
        )
        stale_verification = future_or_active.filter(
            start_date__lte=today + timedelta(days=30)
        ).filter(Q(last_verified_at__lt=now - timedelta(days=7)) | Q(last_verified_at__isnull=True))
        stale_sources = EventSource.objects.filter(
            Q(checked_at__lt=now - timedelta(days=30)) | Q(checked_at__isnull=True),
            event__is_active=True,
        )

        rows = (
            ("Total eventos activos", active.count()),
            ("Eventos reales/importados", active.filter(has_source=True).count()),
            ("Eventos sin fuentes", active.filter(has_source=False).count()),
            ("Eventos sin fuente oficial", active.filter(has_official_source=False).count()),
            ("Eventos needs_review", active.filter(verification_status=Event.VerificationStatus.NEEDS_REVIEW).count()),
            ("Eventos con programación partial", active.filter(program_status=Event.ProgramStatus.PARTIAL).count()),
            ("Eventos con programación unknown", active.filter(program_status=Event.ProgramStatus.UNKNOWN).count()),
            ("Eventos próximos sin programación", upcoming_without_program.count()),
            ("Fuentes no revisadas recientemente (30 días)", stale_sources.count()),
            ("Eventos cercanos con verificación antigua (7 días)", stale_verification.count()),
        )
        self.stdout.write("Auditoría editorial de eventos")
        for label, count in rows:
            self.stdout.write(f"{label}: {count}")
        if stale_verification.exists():
            self.stdout.write(self.style.WARNING("Revisar frescura: " + ", ".join(stale_verification.values_list("title", flat=True))))
