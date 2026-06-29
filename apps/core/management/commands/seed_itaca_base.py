from django.core.management.base import BaseCommand

from apps.destinations.models import Destination
from apps.places.models import Category, Place, Service


class Command(BaseCommand):
    help = "Create idempotent base data for Itaca development."

    def handle(self, *args, **options):
        created = {
            "destinations": 0,
            "categories": 0,
            "services": 0,
            "places": 0,
        }
        updated = {
            "destinations": 0,
            "categories": 0,
            "services": 0,
            "places": 0,
        }

        villanueva, was_created = Destination.objects.update_or_create(
            slug="villanueva-casanare",
            defaults={
                "name": "Villanueva",
                "department": "Casanare",
                "country": "Colombia",
                "tourism_slogan": "El viaje empieza en el sur de Casanare",
                "short_description": (
                    "Un destino de naturaleza, descanso, cultura llanera y "
                    "experiencias locales."
                ),
                "visual_theme": (
                    "Llano, sabana, agua, naturaleza, cacao, caminos rurales, "
                    "atardeceres y cultura llanera."
                ),
                "primary_color": "#1F6F43",
                "secondary_color": "#E6B85C",
                "accent_color": "#2F80ED",
                "latitude": "4.609710",
                "longitude": "-72.929160",
                "is_featured": True,
                "is_active": True,
            },
        )
        _count(created, updated, "destinations", was_created)

        categories = self._seed_categories(created, updated)
        services = self._seed_services(created, updated)
        self._seed_places(villanueva, categories, services, created, updated)

        self.stdout.write(self.style.SUCCESS("Datos base de Itaca listos."))
        for key in ("destinations", "categories", "services", "places"):
            self.stdout.write(
                f"{key}: {created[key]} creados, {updated[key]} actualizados"
            )

    def _seed_categories(self, created, updated):
        category_data = [
            {
                "name": "Restaurantes",
                "slug": "restaurantes",
                "description": "Lugares ficticios para comer y descubrir sabores locales.",
                "icon_name": "utensils",
                "color": "#D97706",
            },
            {
                "name": "Hoteles",
                "slug": "hoteles",
                "description": "Alojamientos ficticios para descanso urbano o rural.",
                "icon_name": "hotel",
                "color": "#2563EB",
            },
            {
                "name": "Cabañas",
                "slug": "cabanas",
                "description": "Estancias ficticias para desconexion y naturaleza.",
                "icon_name": "home",
                "color": "#166534",
            },
            {
                "name": "Glamping",
                "slug": "glamping",
                "description": "Experiencias ficticias de alojamiento al aire libre.",
                "icon_name": "tent",
                "color": "#7C3AED",
            },
            {
                "name": "Piscinas y pasadías",
                "slug": "piscinas-y-pasadias",
                "description": "Espacios ficticios de descanso, agua y dia familiar.",
                "icon_name": "waves",
                "color": "#0284C7",
            },
            {
                "name": "Cafeterías",
                "slug": "cafeterias",
                "description": "Cafes ficticios para encuentros, cacao y productos locales.",
                "icon_name": "coffee",
                "color": "#92400E",
            },
            {
                "name": "Bares",
                "slug": "bares",
                "description": "Sitios ficticios de encuentro social y musica.",
                "icon_name": "glass-water",
                "color": "#BE123C",
            },
            {
                "name": "Naturaleza",
                "slug": "naturaleza",
                "description": "Lugares ficticios asociados a paisajes y vida al aire libre.",
                "icon_name": "leaf",
                "color": "#15803D",
            },
            {
                "name": "Servicios turísticos",
                "slug": "servicios-turisticos",
                "description": "Servicios ficticios de apoyo al visitante.",
                "icon_name": "map",
                "color": "#0F766E",
            },
            {
                "name": "Eventos y cultura",
                "slug": "eventos-y-cultura",
                "description": "Espacios ficticios para cultura local y encuentros.",
                "icon_name": "music",
                "color": "#B45309",
            },
        ]

        categories = {}
        for item in category_data:
            category, was_created = Category.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "icon_name": item["icon_name"],
                    "color": item["color"],
                    "is_active": True,
                },
            )
            categories[item["slug"]] = category
            _count(created, updated, "categories", was_created)

        return categories

    def _seed_services(self, created, updated):
        service_data = [
            ("Parqueadero", "parqueadero", "parking-circle"),
            ("Wi-Fi", "wi-fi", "wifi"),
            ("Piscina", "piscina", "waves"),
            ("Aire acondicionado", "aire-acondicionado", "snowflake"),
            ("Pet friendly", "pet-friendly", "paw-print"),
            ("Restaurante", "restaurante", "utensils"),
            ("Reservas por WhatsApp", "reservas-por-whatsapp", "message-circle"),
            ("Familiar", "familiar", "users"),
            ("Zona verde", "zona-verde", "trees"),
            ("Comida típica", "comida-tipica", "chef-hat"),
            ("Música en vivo", "musica-en-vivo", "music"),
            ("Vista natural", "vista-natural", "mountain"),
        ]

        services = {}
        for name, slug, icon_name in service_data:
            service, was_created = Service.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "icon_name": icon_name,
                    "is_active": True,
                },
            )
            services[slug] = service
            _count(created, updated, "services", was_created)

        return services

    def _seed_places(self, destination, categories, services, created, updated):
        # Estas coordenadas son aproximadas y se usan solo para desarrollo.
        # No representan ubicaciones reales de establecimientos.
        place_data = [
            {
                "name": "Sabana Café Local",
                "slug": "sabana-cafe-local",
                "category": "cafeterias",
                "short_description": "Cafe ficticio inspirado en cacao y encuentros locales.",
                "description": "Lugar ficticio de desarrollo para probar cafeterias en Itaca.",
                "address": "Dirección ficticia 1, Villanueva",
                "neighborhood_or_sector": "Centro ficticio",
                "whatsapp_number": "+57 300 100 0001",
                "latitude": "4.610820",
                "longitude": "-72.928340",
                "price_range": "$$",
                "opening_hours": "Lunes a sabado, horario ficticio de desarrollo.",
                "services": ["wi-fi", "comida-tipica", "familiar"],
                "is_featured": True,
                "is_verified": True,
            },
            {
                "name": "Hotel Camino del Llano",
                "slug": "hotel-camino-del-llano",
                "category": "hoteles",
                "short_description": "Hotel ficticio para validar alojamiento multi-destino.",
                "description": "Dato semilla ficticio; no representa un negocio real.",
                "address": "Dirección ficticia 2, Villanueva",
                "neighborhood_or_sector": "Entrada urbana ficticia",
                "whatsapp_number": "+57 300 100 0002",
                "latitude": "4.606950",
                "longitude": "-72.925780",
                "price_range": "Desde $120.000",
                "opening_hours": "Todos los dias, horario ficticio de desarrollo.",
                "services": ["parqueadero", "wi-fi", "aire-acondicionado"],
                "is_featured": True,
                "is_verified": False,
            },
            {
                "name": "Cabañas Río Claro",
                "slug": "cabanas-rio-claro",
                "category": "cabanas",
                "short_description": "Cabañas ficticias para descanso cerca de naturaleza.",
                "description": "Dato semilla ficticio para probar alojamientos rurales.",
                "address": "Via rural ficticia 3, Villanueva",
                "neighborhood_or_sector": "Sector rural ficticio",
                "whatsapp_number": "+57 300 100 0003",
                "latitude": "4.615360",
                "longitude": "-72.934210",
                "price_range": "Consultar",
                "opening_hours": "Reservas ficticias con disponibilidad variable.",
                "services": ["zona-verde", "vista-natural", "familiar"],
                "is_featured": False,
                "is_verified": False,
            },
            {
                "name": "Piscina El Descanso",
                "slug": "piscina-el-descanso",
                "category": "piscinas-y-pasadias",
                "short_description": "Piscina ficticia para planes familiares y pasadia.",
                "description": "Lugar ficticio de desarrollo para validar categorias acuaticas.",
                "address": "Dirección ficticia 4, Villanueva",
                "neighborhood_or_sector": "Zona campestre ficticia",
                "whatsapp_number": "+57 300 100 0004",
                "latitude": "4.604880",
                "longitude": "-72.932670",
                "price_range": "$",
                "opening_hours": "Fines de semana, horario ficticio de desarrollo.",
                "services": ["piscina", "parqueadero", "familiar"],
                "is_featured": False,
                "is_verified": True,
            },
            {
                "name": "Glamping Atardecer Llanero",
                "slug": "glamping-atardecer-llanero",
                "category": "glamping",
                "short_description": "Glamping ficticio inspirado en atardeceres del llano.",
                "description": "Dato semilla ficticio para validar experiencias de alojamiento.",
                "address": "Camino rural ficticio 5, Villanueva",
                "neighborhood_or_sector": "Sabana ficticia",
                "whatsapp_number": "+57 300 100 0005",
                "latitude": "4.618120",
                "longitude": "-72.922850",
                "price_range": "Desde $180.000",
                "opening_hours": "Reservas ficticias todos los dias.",
                "services": ["vista-natural", "zona-verde", "reservas-por-whatsapp"],
                "is_featured": True,
                "is_verified": False,
            },
            {
                "name": "Restaurante Sabor de Ítaca",
                "slug": "restaurante-sabor-de-itaca",
                "category": "restaurantes",
                "short_description": "Restaurante ficticio de comida local para desarrollo.",
                "description": "No representa un negocio real; sirve para probar el MVP.",
                "address": "Dirección ficticia 6, Villanueva",
                "neighborhood_or_sector": "Sector gastronomico ficticio",
                "whatsapp_number": "+57 300 100 0006",
                "latitude": "4.608430",
                "longitude": "-72.930920",
                "price_range": "$$",
                "opening_hours": "Martes a domingo, horario ficticio de desarrollo.",
                "services": ["comida-tipica", "restaurante", "musica-en-vivo"],
                "is_featured": True,
                "is_verified": True,
            },
        ]

        for item in place_data:
            service_slugs = item["services"]
            place, was_created = Place.objects.update_or_create(
                destination=destination,
                slug=item["slug"],
                defaults={
                    "name": item["name"],
                    "category": categories[item["category"]],
                    "short_description": item["short_description"],
                    "description": item["description"],
                    "address": item["address"],
                    "neighborhood_or_sector": item["neighborhood_or_sector"],
                    "whatsapp_number": item["whatsapp_number"],
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                    "price_range": item["price_range"],
                    "opening_hours": item["opening_hours"],
                    "is_featured": item["is_featured"],
                    "is_verified": item["is_verified"],
                    "is_active": True,
                },
            )
            place.services.set([services[slug] for slug in service_slugs])
            _count(created, updated, "places", was_created)


def _count(created, updated, key, was_created):
    if was_created:
        created[key] += 1
        return

    updated[key] += 1
