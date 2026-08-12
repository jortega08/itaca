import json
import math
from collections import Counter
from datetime import datetime, time
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import URLValidator
from django.contrib.gis.geos import LineString, Point
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime, parse_time

from apps.destinations.models import Destination
from apps.events.models import (
    Event,
    EventDay,
    EventProgramItem,
    EventProgramPoint,
    EventSource,
    event_image_upload_to,
)


class Command(BaseCommand):
    help = "Importa eventos editoriales desde un JSON curado e idempotente."

    EVENT_FIELDS = {
        "title",
        "subtitle",
        "short_intro",
        "short_description",
        "description",
        "start_date",
        "end_date",
        "start_time",
        "end_time",
        "location_name",
        "address",
        "category",
        "organizer_name",
        "website_url",
        "ticket_url",
        "instagram_url",
        "is_free",
        "practical_info",
        "accessibility_info",
        "parking_info",
        "transport_info",
        "recommended_for",
        "source_name",
        "source_url",
        "last_verified_at",
        "verification_status",
        "program_status",
        "is_featured",
        "is_active",
    }
    DAY_FIELDS = {"title", "description", "order", "is_active"}
    ITEM_FIELDS = {
        "slug",
        "title",
        "description",
        "start_time",
        "end_time",
        "venue_name",
        "start_point",
        "end_point",
        "route_summary",
        "route_notes",
        "has_detail_page",
        "route_geometry",
        "start_location",
        "end_location",
        "route_distance_km",
        "address",
        "external_map_url",
        "performer",
        "category",
        "is_featured",
        "is_active",
        "order",
    }
    SOURCE_FIELDS = {
        "title",
        "publisher",
        "source_type",
        "scope",
        "is_official",
        "is_primary",
        "published_at",
        "checked_at",
        "notes",
    }
    IMAGE_FIELDS = {
        "cover": "cover_image",
        "hero": "hero_image",
    }
    IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

    def add_arguments(self, parser):
        parser.add_argument("path", type=Path)
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        path = options["path"].resolve()
        dry_run = options["dry_run"]
        payload = self._load(path)
        normalized = self._validate(payload, path)
        counters = Counter()

        with transaction.atomic():
            for entry in normalized:
                self._import_entry(entry, counters, sync_images=not dry_run)
            if dry_run:
                transaction.set_rollback(True)

        mode = "DRY RUN — no se escribieron cambios" if dry_run else "Importación completada"
        self.stdout.write(self.style.SUCCESS(mode))
        for key in (
            "destinations_created",
            "destinations_updated",
            "events_created",
            "events_updated",
            "sources_created",
            "sources_updated",
            "days_created",
            "days_updated",
            "items_created",
            "items_updated",
            "items_deleted",
            "points_created",
            "points_updated",
            "points_deleted",
            "images_synced",
            "images_unchanged",
        ):
            self.stdout.write(f"{key}: {counters[key]}")

    def _load(self, path):
        if not path.is_file():
            raise CommandError(f"No existe el archivo editorial: {path}")
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CommandError(f"JSON editorial inválido: {exc}") from exc

    def _validate(self, payload, batch_path):
        errors = []
        if payload.get("schema_version") != 1:
            errors.append("schema_version debe ser 1.")
        events = payload.get("events")
        if not isinstance(events, list) or not events:
            errors.append("events debe contener al menos un evento.")
            events = []

        normalized = []
        for index, raw in enumerate(events, start=1):
            prefix = f"Evento {index}"
            destination = raw.get("destination") or {}
            event_data = raw.get("event") or {}
            sources = raw.get("sources") or []
            days = raw.get("days") or []
            images = raw.get("images") or {}
            slug = event_data.get("slug")
            title = event_data.get("title")
            destination_slug = destination.get("slug")
            if not slug:
                errors.append(f"{prefix}: falta event.slug.")
            if not title:
                errors.append(f"{prefix}: falta event.title.")
            if not destination_slug:
                errors.append(f"{prefix}: falta destination.slug.")
            if not event_data.get("start_date"):
                errors.append(f"{prefix}: falta event.start_date.")
            if not sources:
                errors.append(f"{prefix}: debe incluir al menos una fuente.")
            if not isinstance(images, dict):
                errors.append(f"{prefix}.images: debe ser un objeto.")
                images = {}

            normalized_images = {}
            for role in self.IMAGE_FIELDS:
                if images.get(role):
                    asset_path = self._asset_path(
                        images[role], batch_path, f"{prefix}.images.{role}", errors
                    )
                    if asset_path:
                        normalized_images[role] = asset_path

            existing_destination = (
                Destination.objects.filter(slug=destination_slug).first()
                if destination_slug
                else None
            )
            if not existing_destination:
                missing = [
                    field
                    for field in ("name", "slug", "department", "region")
                    if not destination.get(field)
                ]
                if missing:
                    errors.append(
                        f"{prefix}: Destination incompleto: requiere revisión editorial "
                        f"({', '.join(missing)})."
                    )
                if destination.get("region") not in dict(Destination.Region.choices):
                    errors.append(f"{prefix}: región de destino inválida.")

            start_date = self._date(event_data.get("start_date"), f"{prefix}.start_date", errors)
            end_date = self._date(event_data.get("end_date"), f"{prefix}.end_date", errors)
            effective_end = end_date or start_date
            if start_date and effective_end and effective_end < start_date:
                errors.append(f"{prefix}: end_date no puede ser anterior a start_date.")
            self._choice(
                event_data.get("verification_status"),
                Event.VerificationStatus,
                f"{prefix}.verification_status",
                errors,
            )
            self._choice(
                event_data.get("program_status"),
                Event.ProgramStatus,
                f"{prefix}.program_status",
                errors,
            )

            normalized_sources = []
            for source_index, source in enumerate(sources, start=1):
                source_prefix = f"{prefix}.sources[{source_index}]"
                if not source.get("url"):
                    errors.append(f"{source_prefix}: falta url.")
                else:
                    try:
                        URLValidator()(source["url"])
                    except ValidationError:
                        errors.append(f"{source_prefix}: URL inválida: {source['url']}")
                if not source.get("title") or not source.get("publisher"):
                    errors.append(f"{source_prefix}: title y publisher son obligatorios.")
                self._choice(source.get("source_type"), EventSource.SourceType, f"{source_prefix}.source_type", errors)
                self._choice(source.get("scope"), EventSource.Scope, f"{source_prefix}.scope", errors)
                source_copy = dict(source)
                for field in ("published_at", "checked_at"):
                    if source_copy.get(field):
                        source_copy[field] = self._datetime(source_copy[field], f"{source_prefix}.{field}", errors)
                normalized_sources.append(source_copy)

            normalized_days = []
            for day_index, day in enumerate(days, start=1):
                day_prefix = f"{prefix}.days[{day_index}]"
                day_date = self._date(day.get("date"), f"{day_prefix}.date", errors)
                if day_date and start_date and effective_end and not start_date <= day_date <= effective_end:
                    errors.append(f"{day_prefix}: EventDay queda fuera del rango del evento.")
                items = []
                for item_index, item in enumerate(day.get("items") or [], start=1):
                    item_prefix = f"{day_prefix}.items[{item_index}]"
                    if not item.get("title"):
                        errors.append(f"{item_prefix}: falta title.")
                    item_copy = dict(item)
                    for field in ("start_time", "end_time"):
                        if item_copy.get(field):
                            item_copy[field] = self._time(item_copy[field], f"{item_prefix}.{field}", errors)
                    if "route_geometry" in item_copy:
                        item_copy["route_geometry"] = self._geometry(
                            item_copy["route_geometry"],
                            "LineString",
                            f"{item_prefix}.route_geometry",
                            errors,
                        )
                    for field in ("start_location", "end_location"):
                        if field in item_copy:
                            item_copy[field] = self._geometry(
                                item_copy[field],
                                "Point",
                                f"{item_prefix}.{field}",
                                errors,
                            )
                    if item_copy.get("route_distance_km") is not None:
                        item_copy["route_distance_km"] = self._decimal(
                            item_copy["route_distance_km"],
                            f"{item_prefix}.route_distance_km",
                            errors,
                        )
                    points_supplied = "points" in item_copy
                    raw_points = item_copy.get("points", [])
                    if not isinstance(raw_points, list):
                        errors.append(f"{item_prefix}.points: debe ser una lista.")
                        raw_points = []
                    normalized_points = []
                    for point_index, point in enumerate(raw_points, start=1):
                        point_prefix = f"{item_prefix}.points[{point_index}]"
                        if not isinstance(point, dict):
                            errors.append(f"{point_prefix}: debe ser un objeto.")
                            continue
                        if not point.get("name"):
                            errors.append(f"{point_prefix}: falta name.")
                        if not point.get("location"):
                            errors.append(f"{point_prefix}: falta location GeoJSON.")
                        self._choice(
                            point.get("point_type", EventProgramPoint.PointType.OTHER),
                            EventProgramPoint.PointType,
                            f"{point_prefix}.point_type",
                            errors,
                        )
                        point_copy = dict(point)
                        point_copy["location"] = self._geometry(
                            point.get("location"),
                            "Point",
                            f"{point_prefix}.location",
                            errors,
                        )
                        point_copy.setdefault("point_type", EventProgramPoint.PointType.OTHER)
                        point_copy.setdefault("order", point_index * 10)
                        point_copy.setdefault("is_active", True)
                        normalized_points.append(point_copy)
                    if points_supplied:
                        item_copy["points"] = normalized_points
                    if item_copy.get("external_map_url"):
                        try:
                            URLValidator()(item_copy["external_map_url"])
                        except ValidationError:
                            errors.append(f"{item_prefix}: external_map_url inválida.")
                    self._choice(item_copy.get("category"), EventProgramItem.Category, f"{item_prefix}.category", errors)
                    items.append(item_copy)
                day_copy = dict(day)
                day_copy["date"] = day_date
                day_copy["items"] = items
                normalized_days.append(day_copy)

            event_copy = dict(event_data)
            event_copy["start_date"] = start_date
            if "end_date" in event_data:
                event_copy["end_date"] = end_date
            for field in ("start_time", "end_time"):
                if event_copy.get(field):
                    event_copy[field] = self._time(event_copy[field], f"{prefix}.{field}", errors)
            if event_copy.get("last_verified_at"):
                event_copy["last_verified_at"] = self._datetime(
                    event_copy["last_verified_at"], f"{prefix}.last_verified_at", errors
                )
            normalized.append(
                {
                    "destination": destination,
                    "event": event_copy,
                    "sources": normalized_sources,
                    "days": normalized_days,
                    "images": normalized_images,
                    "replace_program": bool(raw.get("replace_program", False)),
                }
            )

        if errors:
            raise CommandError("Errores de validación:\n- " + "\n- ".join(errors))
        return normalized

    def _import_entry(self, entry, counters, *, sync_images=True):
        destination_data = entry["destination"]
        destination = Destination.objects.filter(slug=destination_data["slug"]).first()
        created = destination is None
        if created:
            destination = Destination.objects.create(
                slug=destination_data["slug"],
                name=destination_data["name"],
                department=destination_data["department"],
                region=destination_data["region"],
                country=destination_data.get("country", "Colombia"),
                is_active=destination_data.get("is_active", True),
            )
        counters["destinations_created" if created else "destinations_updated"] += 1
        if not created:
            changed = False
            for field in ("name", "department", "region", "country", "is_active"):
                if field in destination_data and getattr(destination, field) != destination_data[field]:
                    setattr(destination, field, destination_data[field])
                    changed = True
            if changed:
                destination.full_clean()
                destination.save()

        event_data = dict(entry["event"])
        slug = event_data.pop("slug")
        supplied = {key: value for key, value in event_data.items() if key in self.EVENT_FIELDS}
        event, created = Event.objects.get_or_create(
            destination=destination,
            slug=slug,
            defaults=supplied,
        )
        counters["events_created" if created else "events_updated"] += 1
        if not created:
            for field, value in supplied.items():
                setattr(event, field, value)
        event.full_clean()
        event.save()

        if sync_images:
            self._sync_event_images(event, entry["images"], counters)

        for source_data in entry["sources"]:
            source_defaults = {
                key: value for key, value in source_data.items() if key in self.SOURCE_FIELDS
            }
            source, source_created = EventSource.objects.update_or_create(
                event=event,
                url=source_data["url"],
                defaults=source_defaults,
            )
            source.full_clean()
            counters["sources_created" if source_created else "sources_updated"] += 1

        kept_item_ids = []
        for day_data in entry["days"]:
            day_defaults = {
                key: value for key, value in day_data.items() if key in self.DAY_FIELDS
            }
            day, day_created = EventDay.objects.update_or_create(
                event=event, date=day_data["date"], defaults=day_defaults
            )
            day.full_clean()
            counters["days_created" if day_created else "days_updated"] += 1
            for item_data in day_data["items"]:
                item, item_created = self._upsert_item(day, item_data)
                if "points" in item_data:
                    self._sync_item_points(item, item_data["points"], counters)
                kept_item_ids.append(item.pk)
                counters["items_created" if item_created else "items_updated"] += 1

        if entry["replace_program"]:
            stale_items = EventProgramItem.objects.filter(event_day__event=event)
            if kept_item_ids:
                stale_items = stale_items.exclude(pk__in=kept_item_ids)
            deleted, _ = stale_items.delete()
            counters["items_deleted"] += deleted

    def _upsert_item(self, day, item_data):
        supplied = {key: value for key, value in item_data.items() if key in self.ITEM_FIELDS}
        item = None
        if supplied.get("slug"):
            item = EventProgramItem.objects.filter(
                event_day=day, slug=supplied["slug"]
            ).first()
        exact_lookup = {
            "event_day": day,
            "start_time": supplied.get("start_time"),
            "title": supplied["title"],
            "venue_name": supplied.get("venue_name", ""),
        }
        if item is None:
            item = EventProgramItem.objects.filter(**exact_lookup).first()
        if item is None:
            stable_match = EventProgramItem.objects.filter(
                event_day=day,
                title=supplied["title"],
                venue_name=supplied.get("venue_name", ""),
            )
            item = stable_match.first() if stable_match.count() == 1 else None
        created = item is None
        if created:
            item = EventProgramItem(event_day=day)
        for field, value in supplied.items():
            setattr(item, field, value)
        item.full_clean()
        item.save()
        return item, created

    def _sync_item_points(self, item, points_data, counters):
        kept_ids = []
        for point_data in points_data:
            lookup = {
                "program_item": item,
                "name": point_data["name"],
                "point_type": point_data.get(
                    "point_type", EventProgramPoint.PointType.OTHER
                ),
                "order": point_data.get("order", 0),
            }
            defaults = {
                "description": point_data.get("description", ""),
                "location": point_data["location"],
                "is_active": point_data.get("is_active", True),
            }
            point, created = EventProgramPoint.objects.update_or_create(
                **lookup,
                defaults=defaults,
            )
            point.full_clean()
            kept_ids.append(point.pk)
            counters["points_created" if created else "points_updated"] += 1

        stale_points = EventProgramPoint.objects.filter(program_item=item)
        if kept_ids:
            stale_points = stale_points.exclude(pk__in=kept_ids)
        deleted, _ = stale_points.delete()
        counters["points_deleted"] += deleted

    def _sync_event_images(self, event, images, counters):
        for role, source_path in images.items():
            field_name = self.IMAGE_FIELDS[role]
            source_digest = self._file_digest(source_path)
            filename = f"{role}-{source_digest[:12]}{source_path.suffix.lower()}"
            storage_name = event_image_upload_to(event, filename).replace("\\", "/")
            image_field = getattr(event, field_name)
            storage = image_field.storage

            if image_field.name == storage_name and storage.exists(storage_name):
                counters["images_unchanged"] += 1
                continue

            if not storage.exists(storage_name):
                with source_path.open("rb") as source:
                    storage_name = storage.save(storage_name, File(source))

            setattr(event, field_name, storage_name)
            event.save(update_fields=[field_name, "updated_at"])
            counters["images_synced"] += 1

    @classmethod
    def _asset_path(cls, value, batch_path, field, errors):
        if not isinstance(value, str):
            errors.append(f"{field}: la ruta debe ser texto.")
            return None

        candidate = (batch_path.parent / value).resolve()
        base_dir = Path(settings.BASE_DIR).resolve()
        try:
            candidate.relative_to(base_dir)
        except ValueError:
            errors.append(f"{field}: la ruta debe permanecer dentro del proyecto.")
            return None

        if candidate.suffix.lower() not in cls.IMAGE_EXTENSIONS:
            errors.append(f"{field}: formato de imagen no permitido.")
            return None
        if not candidate.is_file():
            errors.append(f"{field}: no existe el asset '{value}'.")
            return None
        return candidate

    @staticmethod
    def _file_digest(path):
        digest = sha256()
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def _choice(value, choices, field, errors):
        if value is not None and value not in dict(choices.choices):
            errors.append(f"{field}: valor inválido '{value}'.")

    @staticmethod
    def _date(value, field, errors):
        if value in (None, ""):
            return None
        parsed = parse_date(value) if isinstance(value, str) else value
        if parsed is None:
            errors.append(f"{field}: fecha inválida '{value}'.")
        return parsed

    @staticmethod
    def _time(value, field, errors):
        if value in (None, ""):
            return None
        parsed = parse_time(value) if isinstance(value, str) else value
        if parsed is None or not isinstance(parsed, time):
            errors.append(f"{field}: hora inválida '{value}'.")
        return parsed

    @staticmethod
    def _decimal(value, field, errors):
        try:
            parsed = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            errors.append(f"{field}: decimal inválido '{value}'.")
            return None
        if not parsed.is_finite() or parsed < 0:
            errors.append(f"{field}: debe ser un número positivo finito.")
            return None
        return parsed

    @classmethod
    def _geometry(cls, value, expected_type, field, errors):
        if value in (None, ""):
            return None
        if not isinstance(value, dict):
            errors.append(f"{field}: debe ser un objeto GeoJSON.")
            return None
        if value.get("type") != expected_type:
            errors.append(f"{field}: debe ser GeoJSON {expected_type}.")
            return None

        coordinates = value.get("coordinates")
        if expected_type == "Point":
            point = cls._coordinate_pair(coordinates, field, errors)
            return Point(*point, srid=4326) if point else None

        if not isinstance(coordinates, list) or len(coordinates) < 2:
            errors.append(f"{field}: LineString requiere al menos dos coordenadas.")
            return None
        line_coordinates = []
        for index, coordinate in enumerate(coordinates):
            pair = cls._coordinate_pair(
                coordinate,
                f"{field}.coordinates[{index}]",
                errors,
            )
            if pair:
                line_coordinates.append(pair)
        if len(line_coordinates) != len(coordinates):
            return None
        return LineString(line_coordinates, srid=4326)

    @staticmethod
    def _coordinate_pair(value, field, errors):
        if not isinstance(value, list) or len(value) != 2:
            errors.append(f"{field}: coordenada inválida; usa [longitud, latitud].")
            return None
        longitude, latitude = value
        if (
            isinstance(longitude, bool)
            or isinstance(latitude, bool)
            or not isinstance(longitude, (int, float))
            or not isinstance(latitude, (int, float))
            or not math.isfinite(longitude)
            or not math.isfinite(latitude)
        ):
            errors.append(f"{field}: longitud y latitud deben ser números finitos.")
            return None
        if not -180 <= longitude <= 180 or not -90 <= latitude <= 90:
            errors.append(f"{field}: coordenada fuera de rango WGS84.")
            return None
        return (longitude, latitude)

    @staticmethod
    def _datetime(value, field, errors):
        parsed = parse_datetime(value) if isinstance(value, str) else value
        if parsed is None and isinstance(value, str):
            parsed_date = parse_date(value)
            if parsed_date:
                parsed = datetime.combine(parsed_date, time.min)
        if parsed is None:
            errors.append(f"{field}: fecha/hora inválida '{value}'.")
            return None
        if timezone.is_naive(parsed):
            parsed = timezone.make_aware(parsed)
        return parsed
