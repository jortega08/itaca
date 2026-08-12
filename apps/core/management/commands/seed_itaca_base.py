from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.core.dates import get_current_or_next_weekend_window
from apps.destinations.models import Destination
from apps.events.models import Event, EventDay, EventProgramItem
from apps.experiences.models import Experience
from apps.places.models import (
    Category,
    Place,
    PlaceExternalReviewSource,
    PlaceHighlight,
    Service,
)
from apps.routes.models import Route, RouteStop


class Command(BaseCommand):
    help = "Create idempotent base data for Itaca development."

    def handle(self, *args, **options):
        created = {
            "destinations": 0,
            "categories": 0,
            "services": 0,
            "places": 0,
            "place_highlights": 0,
            "place_review_sources": 0,
            "events": 0,
            "event_days": 0,
            "event_program_items": 0,
            "routes": 0,
            "route_stops": 0,
            "experiences": 0,
        }
        updated = {
            "destinations": 0,
            "categories": 0,
            "services": 0,
            "places": 0,
            "place_highlights": 0,
            "place_review_sources": 0,
            "events": 0,
            "event_days": 0,
            "event_program_items": 0,
            "routes": 0,
            "route_stops": 0,
            "experiences": 0,
        }

        villanueva, was_created = Destination.objects.update_or_create(
            slug="villanueva-casanare",
            defaults={
                "name": "Villanueva",
                "department": "Casanare",
                "region": Destination.Region.ORINOQUIA,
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
        places = self._seed_places(villanueva, categories, services, created, updated)
        self._seed_events(villanueva, places, created, updated)
        self._seed_routes(villanueva, places, created, updated)
        self._seed_experiences(villanueva, places, created, updated)

        self.stdout.write(self.style.SUCCESS("Datos base de Itaca listos."))
        for key in (
            "destinations",
            "categories",
            "services",
            "places",
            "place_highlights",
            "place_review_sources",
            "events",
            "event_days",
            "event_program_items",
            "routes",
            "route_stops",
            "experiences",
        ):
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
        places = {}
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
                "landing_headline": "Café y encuentros con sabor de sabana",
                "landing_subheadline": (
                    "Un café ficticio para conversar, probar cacao local y empezar "
                    "el recorrido por Villanueva."
                ),
                "landing_intro": (
                    "Sabana Café Local es un lugar ficticio creado para mostrar cómo "
                    "una cafetería puede usar su landing dentro de Ítaca. Combina "
                    "ambiente tranquilo, productos inspirados en sabores locales y "
                    "atención cercana para visitantes y vecinos."
                ),
                "promo_text": "Ideal para pausas tranquilas, encuentros de trabajo y tardes de café.",
                "featured_message": (
                    "Aquí el visitante encuentra una parada sencilla para conversar, "
                    "descansar y conectar con una versión ficticia de la cultura cafetera local."
                ),
                "main_cta_type": Place.MainCtaType.WHATSAPP,
                "main_cta_label": "Escribir por WhatsApp",
                "menu_url": "https://example.com/menu/sabana-cafe-local",
                "brand_primary_color": "#6B3F24",
                "brand_secondary_color": "#D9A05B",
                "brand_accent_color": "#2F684F",
                "highlights": [
                    {
                        "title": "Café local",
                        "description": "Bebidas ficticias inspiradas en cacao, café y sabores de la región.",
                        "icon_name": "coffee",
                        "order": 1,
                    },
                    {
                        "title": "Ambiente tranquilo",
                        "description": "Un espacio pensado para conversar, leer o iniciar el recorrido.",
                        "icon_name": "armchair",
                        "order": 2,
                    },
                    {
                        "title": "Atención por WhatsApp",
                        "description": "Contacto directo para confirmar horarios ficticios de demostración.",
                        "icon_name": "message-circle",
                        "order": 3,
                    },
                ],
                "review_sources": [
                    {
                        "platform": PlaceExternalReviewSource.Platform.GOOGLE,
                        "profile_url": "https://example.com/reputacion/sabana-cafe-google",
                        "external_place_id": "demo-google-sabana-cafe",
                        "rating": "4.60",
                        "review_count": 86,
                        "summary": (
                            "Fuente ficticia con menciones agregadas a atención amable, "
                            "bebidas calientes y ambiente tranquilo."
                        ),
                        "order": 1,
                    },
                    {
                        "platform": PlaceExternalReviewSource.Platform.TRIPADVISOR,
                        "profile_url": "https://example.com/reputacion/sabana-cafe-tripadvisor",
                        "external_place_id": "demo-tripadvisor-sabana-cafe",
                        "rating": "4.40",
                        "review_count": 24,
                        "summary": "Perfil ficticio para validar reputación externa sin copiar reseñas.",
                        "order": 2,
                    },
                    {
                        "platform": PlaceExternalReviewSource.Platform.FACEBOOK,
                        "profile_url": "https://example.com/reputacion/sabana-cafe-facebook",
                        "rating": "4.70",
                        "review_count": 41,
                        "summary": "Página ficticia con señales agregadas de comunidad y cercanía.",
                        "order": 3,
                    },
                ],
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
                "landing_headline": "Comida llanera con sabor local",
                "landing_subheadline": "Un espacio familiar ficticio para disfrutar Villanueva.",
                "landing_intro": (
                    "Restaurante Sabor de Ítaca es un dato semilla ficticio para "
                    "validar una landing comercial gastronómica. Presenta platos "
                    "tradicionales imaginarios, ambiente cálido y una invitación clara "
                    "a contactar el lugar desde la página."
                ),
                "promo_text": "Ideal para almuerzos familiares y encuentros de fin de semana.",
                "featured_message": (
                    "La propuesta ficticia combina ambiente tranquilo, atención cercana "
                    "y sabores inspirados en la cultura llanera."
                ),
                "main_cta_type": Place.MainCtaType.WHATSAPP,
                "main_cta_label": "Contactar por WhatsApp",
                "menu_url": "https://example.com/menu/restaurante-sabor-de-itaca",
                "brand_primary_color": "#8A3E24",
                "brand_secondary_color": "#E6B85C",
                "brand_accent_color": "#2F684F",
                "highlights": [
                    {
                        "title": "Comida típica",
                        "description": "Platos ficticios inspirados en sabores del llano.",
                        "icon_name": "chef-hat",
                        "order": 1,
                    },
                    {
                        "title": "Ambiente familiar",
                        "description": "Un lugar semilla para mostrar planes compartidos en Ítaca.",
                        "icon_name": "users",
                        "order": 2,
                    },
                    {
                        "title": "Música en vivo",
                        "description": "Destacado ficticio para validar mensajes comerciales controlados.",
                        "icon_name": "music",
                        "order": 3,
                    },
                ],
                "review_sources": [
                    {
                        "platform": PlaceExternalReviewSource.Platform.GOOGLE,
                        "profile_url": "https://example.com/reputacion/restaurante-sabor-google",
                        "external_place_id": "demo-google-restaurante-sabor",
                        "rating": "4.50",
                        "review_count": 132,
                        "summary": (
                            "Fuente ficticia con métricas agregadas sobre comida típica, "
                            "ambiente familiar y ubicación."
                        ),
                        "order": 1,
                    },
                    {
                        "platform": PlaceExternalReviewSource.Platform.TRIPADVISOR,
                        "profile_url": "https://example.com/reputacion/restaurante-sabor-tripadvisor",
                        "external_place_id": "demo-tripadvisor-restaurante-sabor",
                        "rating": "4.30",
                        "review_count": 38,
                        "summary": "Perfil ficticio para demostrar enlaces a reseñas externas.",
                        "order": 2,
                    },
                    {
                        "platform": PlaceExternalReviewSource.Platform.FACEBOOK,
                        "profile_url": "https://example.com/reputacion/restaurante-sabor-facebook",
                        "rating": "4.80",
                        "review_count": 57,
                        "summary": "Página ficticia con señales agregadas de atención cercana.",
                        "order": 3,
                    },
                ],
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
                    "landing_headline": item.get("landing_headline", ""),
                    "landing_subheadline": item.get("landing_subheadline", ""),
                    "landing_intro": item.get("landing_intro", ""),
                    "promo_text": item.get("promo_text", ""),
                    "featured_message": item.get("featured_message", ""),
                    "main_cta_type": item.get("main_cta_type", ""),
                    "main_cta_label": item.get("main_cta_label", ""),
                    "menu_url": item.get("menu_url", ""),
                    "video_url": item.get("video_url", ""),
                    "brand_primary_color": item.get("brand_primary_color", ""),
                    "brand_secondary_color": item.get("brand_secondary_color", ""),
                    "brand_accent_color": item.get("brand_accent_color", ""),
                    "is_featured": item["is_featured"],
                    "is_verified": item["is_verified"],
                    "is_active": True,
                },
            )
            place.services.set([services[slug] for slug in service_slugs])
            self._seed_place_highlights(place, item.get("highlights", []), created, updated)
            self._seed_place_review_sources(
                place,
                item.get("review_sources", []),
                created,
                updated,
            )
            places[item["slug"]] = place
            _count(created, updated, "places", was_created)

        return places

    def _seed_place_highlights(self, place, highlights, created, updated):
        for highlight_data in highlights:
            _, was_created = PlaceHighlight.objects.update_or_create(
                place=place,
                title=highlight_data["title"],
                defaults={
                    "description": highlight_data.get("description", ""),
                    "icon_name": highlight_data.get("icon_name", ""),
                    "order": highlight_data.get("order", 0),
                    "is_active": highlight_data.get("is_active", True),
                },
            )
            _count(created, updated, "place_highlights", was_created)

    def _seed_place_review_sources(self, place, review_sources, created, updated):
        for source_data in review_sources:
            _, was_created = PlaceExternalReviewSource.objects.update_or_create(
                place=place,
                platform=source_data["platform"],
                profile_url=source_data["profile_url"],
                defaults={
                    "external_place_id": source_data.get("external_place_id", ""),
                    "rating": source_data.get("rating"),
                    "review_count": source_data.get("review_count"),
                    "summary": source_data.get("summary", ""),
                    "last_synced_at": source_data.get("last_synced_at"),
                    "is_active": source_data.get("is_active", True),
                    "order": source_data.get("order", 0),
                },
            )
            _count(created, updated, "place_review_sources", was_created)

    def _seed_events(self, destination, places, created, updated):
        # Eventos ficticios de desarrollo. No representan programación oficial.
        # Las coordenadas son aproximadas y se usan solo para validar la agenda local.
        today = timezone.localdate()
        weekend_start, weekend_end = get_current_or_next_weekend_window(today)
        event_data = [
            {
                "title": "Festival Local de Sabores Llaneros",
                "slug": "festival-local-de-sabores-llaneros",
                "category": Event.Category.GASTRONOMY,
                "subtitle": "Tres días ficticios para saborear, encontrarse y recorrer Villanueva.",
                "short_intro": (
                    "Una celebración de desarrollo que convierte la agenda gastronómica "
                    "en punto de partida para explorar el destino."
                ),
                "short_description": "Evento ficticio para probar agenda gastronómica local.",
                "description": (
                    "Programación ficticia de desarrollo con muestras de cocina, "
                    "sabores locales y encuentros comunitarios."
                ),
                "start_date": today + timedelta(days=18),
                "end_date": today + timedelta(days=20),
                "start_time": time(10, 0),
                "end_time": time(18, 0),
                "location_name": "Plazoleta ficticia de sabores",
                "address": "Dirección ficticia de evento 1, Villanueva",
                "latitude": "4.609950",
                "longitude": "-72.928980",
                "organizer_name": "Equipo local ficticio de Ítaca",
                "contact_phone": "+57 300 200 0001",
                "contact_whatsapp": "+57 300 200 0001",
                "contact_email": "eventos-demo@itaca.local",
                "website_url": "https://example.com/eventos/sabores-llaneros",
                "ticket_url": "",
                "instagram_url": "https://www.instagram.com/",
                "is_free": True,
                "recommended_for": "Familias, parejas y amantes de la gastronomía",
                "practical_info": (
                    "Lleva hidratación y protección solar. Confirma los horarios antes "
                    "de desplazarte: todo el contenido de esta semilla es ficticio."
                ),
                "transport_info": "Punto ficticio accesible desde el centro del municipio.",
                "parking_info": "Parqueadero ficticio sujeto a disponibilidad.",
                "accessibility_info": "Zona principal ficticia a nivel y con acceso peatonal.",
                "source_name": "Organización ficticia del evento",
                "source_url": "https://example.com/fuente/festival-sabores-llaneros",
                "last_verified_at": timezone.now(),
                "verification_status": Event.VerificationStatus.PENDING,
                "is_featured": True,
                "program": [
                    {
                        "day_offset": 0,
                        "day_title": "Día de apertura",
                        "title": "Apertura del festival",
                        "start_time": time(9, 0),
                        "venue_name": "Plazoleta ficticia de sabores",
                        "category": EventProgramItem.Category.CULTURAL,
                    },
                    {
                        "day_offset": 0,
                        "day_title": "Día de apertura",
                        "title": "Muestra de cocina llanera",
                        "start_time": time(11, 0),
                        "place_slug": "restaurante-sabor-de-itaca",
                        "category": EventProgramItem.Category.GASTRONOMY,
                    },
                    {
                        "day_offset": 0,
                        "day_title": "Día de apertura",
                        "title": "Concierto de bienvenida",
                        "start_time": time(20, 0),
                        "venue_name": "Tarima ficticia principal",
                        "performer": "Agrupación ficticia del llano",
                        "category": EventProgramItem.Category.MUSIC,
                        "is_featured": True,
                    },
                    {
                        "day_offset": 1,
                        "day_title": "Día de sabores",
                        "title": "Mercado de productores",
                        "start_time": time(8, 0),
                        "venue_name": "Corredor gastronómico ficticio",
                        "category": EventProgramItem.Category.GASTRONOMY,
                    },
                    {
                        "day_offset": 1,
                        "day_title": "Día de sabores",
                        "title": "Taller familiar de cacao",
                        "start_time": time(10, 30),
                        "venue_name": "Aula taller ficticia",
                        "category": EventProgramItem.Category.FAMILY,
                    },
                    {
                        "day_offset": 1,
                        "day_title": "Día de sabores",
                        "title": "Desfile de cocinas locales",
                        "start_time": time(15, 0),
                        "venue_name": "Avenida principal ficticia",
                        "category": EventProgramItem.Category.PARADE,
                        "is_featured": True,
                    },
                    {
                        "day_offset": 1,
                        "day_title": "Día de sabores",
                        "title": "Noche de música y tradición",
                        "start_time": time(20, 0),
                        "venue_name": "Tarima ficticia principal",
                        "performer": "Invitados ficticios",
                        "category": EventProgramItem.Category.MUSIC,
                    },
                    {
                        "day_offset": 2,
                        "day_title": "Día de cierre",
                        "title": "Caminata al mercado",
                        "start_time": time(8, 30),
                        "venue_name": "Punto de encuentro ficticio",
                        "category": EventProgramItem.Category.FAMILY,
                    },
                    {
                        "day_offset": 2,
                        "day_title": "Día de cierre",
                        "title": "Conversatorio de memoria culinaria",
                        "start_time": time(11, 0),
                        "venue_name": "Auditorio ficticio",
                        "category": EventProgramItem.Category.ACADEMIC,
                    },
                    {
                        "day_offset": 2,
                        "day_title": "Día de cierre",
                        "title": "Acto de clausura",
                        "start_time": time(17, 0),
                        "venue_name": "Tarima ficticia principal",
                        "category": EventProgramItem.Category.CULTURAL,
                    },
                ],
            },
            {
                "title": "Encuentro Cultural Ítaca",
                "slug": "encuentro-cultural-itaca",
                "category": Event.Category.CULTURE,
                "short_description": "Encuentro ficticio de música, memoria local y cultura.",
                "description": (
                    "Evento semilla ficticio para validar páginas de detalle, "
                    "filtros por cultura y próximos eventos por destino."
                ),
                "start_date": today - timedelta(days=1),
                "end_date": today + timedelta(days=1),
                "start_time": time(16, 0),
                "end_time": time(21, 0),
                "location_name": "Casa cultural ficticia",
                "address": "Dirección ficticia de evento 2, Villanueva",
                "latitude": "4.611320",
                "longitude": "-72.930140",
                "organizer_name": "Colectivo cultural ficticio",
                "contact_phone": "+57 300 200 0002",
                "contact_whatsapp": "+57 300 200 0002",
                "contact_email": "cultura-demo@itaca.local",
                "website_url": "",
                "instagram_url": "https://www.instagram.com/",
                "is_featured": True,
            },
            {
                "title": "Mercado Campesino de Fin de Semana",
                "slug": "mercado-campesino-de-fin-de-semana",
                "category": Event.Category.LOCAL_COMMERCE,
                "short_description": "Mercado ficticio con productos locales y ambiente familiar.",
                "description": (
                    "Dato semilla ficticio para probar comercio local dentro de la agenda "
                    "pública de un destino."
                ),
                "start_date": weekend_start,
                "end_date": weekend_end,
                "start_time": time(8, 0),
                "end_time": time(14, 0),
                "location_name": "Parque de mercado ficticio",
                "address": "Dirección ficticia de evento 3, Villanueva",
                "latitude": "4.607820",
                "longitude": "-72.927860",
                "organizer_name": "Red campesina ficticia",
                "contact_phone": "+57 300 200 0003",
                "contact_whatsapp": "+57 300 200 0003",
                "contact_email": "mercado-demo@itaca.local",
                "website_url": "",
                "instagram_url": "",
                "is_featured": False,
            },
            {
                "title": "Caminata Natural por la Sabana",
                "slug": "caminata-natural-por-la-sabana",
                "category": Event.Category.NATURE,
                "short_description": "Actividad ficticia para validar eventos de naturaleza.",
                "description": (
                    "Recorrido ficticio de desarrollo pensado para probar fechas, "
                    "ubicación, contacto y agenda territorial."
                ),
                "start_date": today + timedelta(days=25),
                "end_date": None,
                "start_time": time(6, 30),
                "end_time": time(10, 30),
                "location_name": "Punto de encuentro rural ficticio",
                "address": "Camino rural ficticio de evento 4, Villanueva",
                "latitude": "4.616480",
                "longitude": "-72.936100",
                "organizer_name": "Guías locales ficticios",
                "contact_phone": "+57 300 200 0004",
                "contact_whatsapp": "+57 300 200 0004",
                "contact_email": "naturaleza-demo@itaca.local",
                "website_url": "https://example.com/eventos/caminata-sabana",
                "instagram_url": "",
                "is_featured": False,
            },
        ]

        for item in event_data:
            event, was_created = Event.objects.update_or_create(
                destination=destination,
                slug=item["slug"],
                defaults={
                    "title": item["title"],
                    "category": item["category"],
                    "subtitle": item.get("subtitle", ""),
                    "short_intro": item.get("short_intro", ""),
                    "short_description": item["short_description"],
                    "description": item["description"],
                    "start_date": item["start_date"],
                    "end_date": item["end_date"],
                    "start_time": item["start_time"],
                    "end_time": item["end_time"],
                    "location_name": item["location_name"],
                    "address": item["address"],
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                    "organizer_name": item["organizer_name"],
                    "contact_phone": item["contact_phone"],
                    "contact_whatsapp": item["contact_whatsapp"],
                    "contact_email": item["contact_email"],
                    "website_url": item["website_url"],
                    "ticket_url": item.get("ticket_url", ""),
                    "instagram_url": item["instagram_url"],
                    "is_free": item.get("is_free"),
                    "recommended_for": item.get("recommended_for", ""),
                    "practical_info": item.get("practical_info", ""),
                    "transport_info": item.get("transport_info", ""),
                    "parking_info": item.get("parking_info", ""),
                    "accessibility_info": item.get("accessibility_info", ""),
                    "source_name": item.get("source_name", ""),
                    "source_url": item.get("source_url", ""),
                    "last_verified_at": item.get("last_verified_at"),
                    "verification_status": item.get(
                        "verification_status", Event.VerificationStatus.DRAFT
                    ),
                    "is_featured": item["is_featured"],
                    "is_active": True,
                },
            )
            _count(created, updated, "events", was_created)
            self._seed_event_program(
                event,
                item.get("program", []),
                places,
                created,
                updated,
            )

    def _seed_event_program(self, event, program, places, created, updated):
        days = {}
        for item_order, item in enumerate(program, start=1):
            day_date = event.start_date + timedelta(days=item["day_offset"])
            if day_date not in days:
                day_order = len(days) + 1
                day, was_created = EventDay.objects.update_or_create(
                    event=event,
                    order=day_order,
                    defaults={
                        "date": day_date,
                        "title": item["day_title"],
                        "description": "Programación ficticia para validar la superlanding.",
                        "is_active": True,
                    },
                )
                days[day_date] = day
                _count(created, updated, "event_days", was_created)

            day = days[day_date]
            day_item_order = sum(
                1
                for previous in program[:item_order]
                if previous["day_offset"] == item["day_offset"]
            )
            place = places.get(item.get("place_slug"))
            _, was_created = EventProgramItem.objects.update_or_create(
                event_day=day,
                order=day_item_order,
                defaults={
                    "title": item["title"],
                    "description": item.get(
                        "description", "Actividad ficticia de la programación semilla."
                    ),
                    "start_time": item.get("start_time"),
                    "end_time": item.get("end_time"),
                    "venue_name": item.get("venue_name", ""),
                    "address": item.get("address", ""),
                    "place": place,
                    "external_map_url": item.get("external_map_url", ""),
                    "performer": item.get("performer", ""),
                    "category": item.get("category", EventProgramItem.Category.OTHER),
                    "is_featured": item.get("is_featured", False),
                    "is_active": True,
                },
            )
            _count(created, updated, "event_program_items", was_created)

    def _seed_routes(self, destination, places, created, updated):
        # Rutas ficticias de desarrollo. No representan planes oficiales.
        route_data = [
            {
                "title": "Plan familiar de un día en Villanueva",
                "slug": "plan-familiar-de-un-dia-en-villanueva",
                "route_type": Route.RouteType.FAMILY,
                "duration": "1 día",
                "difficulty": Route.Difficulty.LOW,
                "recommended_for": "Familias con niños y visitantes de primera vez",
                "short_description": "Plan ficticio para combinar café, piscina, comida local y descanso.",
                "description": (
                    "Ruta semilla ficticia para validar planes familiares por destino. "
                    "No representa una recomendación oficial ni un recorrido operado."
                ),
                "is_featured": True,
                "stops": [
                    {
                        "order": 1,
                        "place": "sabana-cafe-local",
                        "title": "Desayuno tranquilo en Sabana Café Local",
                        "description": "Inicio sugerido con café y conversación antes de recorrer el destino.",
                        "estimated_time": "1 hora",
                        "tips": "Verifica horarios antes de salir; este dato es ficticio de desarrollo.",
                    },
                    {
                        "order": 2,
                        "place": "piscina-el-descanso",
                        "title": "Mañana de piscina en Piscina El Descanso",
                        "description": "Parada pensada para refrescarse y descansar en familia.",
                        "estimated_time": "3 horas",
                        "tips": "Lleva hidratación y protector solar.",
                    },
                    {
                        "order": 3,
                        "place": "restaurante-sabor-de-itaca",
                        "title": "Almuerzo en Restaurante Sabor de Ítaca",
                        "description": "Momento de comida local dentro del plan familiar ficticio.",
                        "estimated_time": "1 hora y 30 minutos",
                        "tips": "Consulta disponibilidad por WhatsApp si usas estos datos en demo.",
                    },
                    {
                        "order": 4,
                        "place": None,
                        "title": "Tarde de descanso en zona verde",
                        "description": "Cierre libre para caminar, conversar y tomar fotografías del atardecer.",
                        "estimated_time": "1 hora",
                        "tips": "Parada libre sin lugar registrado asociado.",
                    },
                ],
            },
            {
                "title": "Ruta de sabores locales",
                "slug": "ruta-de-sabores-locales",
                "route_type": Route.RouteType.GASTRONOMIC,
                "duration": "Medio día",
                "difficulty": Route.Difficulty.LOW,
                "recommended_for": "Parejas, amigos y amantes de la gastronomía local",
                "short_description": "Recorrido ficticio para probar café, comida típica y ambiente local.",
                "description": (
                    "Ruta gastronómica ficticia para validar paradas asociadas a lugares "
                    "del directorio sin crear reservas ni pedidos."
                ),
                "is_featured": True,
                "stops": [
                    {
                        "order": 1,
                        "place": "sabana-cafe-local",
                        "title": "Café y cacao como primera parada",
                        "description": "Inicio suave para conversar sobre sabores locales.",
                        "estimated_time": "45 minutos",
                        "tips": "Los nombres y datos son ficticios para desarrollo.",
                    },
                    {
                        "order": 2,
                        "place": "restaurante-sabor-de-itaca",
                        "title": "Comida típica en Restaurante Sabor de Ítaca",
                        "description": "Parada central del recorrido gastronómico ficticio.",
                        "estimated_time": "1 hora y 30 minutos",
                        "tips": "Ideal para validar enlaces a lugares desde rutas.",
                    },
                    {
                        "order": 3,
                        "place": None,
                        "title": "Dulce local y caminata corta",
                        "description": "Recomendación libre para terminar el plan con calma.",
                        "estimated_time": "40 minutos",
                        "tips": "Parada editorial sin negocio asociado.",
                    },
                ],
            },
            {
                "title": "Atardecer y naturaleza en el llano",
                "slug": "atardecer-y-naturaleza-en-el-llano",
                "route_type": Route.RouteType.NATURE,
                "duration": "3 horas",
                "difficulty": Route.Difficulty.MEDIUM,
                "recommended_for": "Turistas que buscan naturaleza, fotografía y descanso",
                "short_description": "Plan ficticio para vivir naturaleza, sabana y cierre de atardecer.",
                "description": (
                    "Ruta de naturaleza ficticia para validar planes sugeridos sin mapa "
                    "de ruta ni cálculo automático de recorridos."
                ),
                "is_featured": False,
                "stops": [
                    {
                        "order": 1,
                        "place": "cabanas-rio-claro",
                        "title": "Punto de encuentro en Cabañas Río Claro",
                        "description": "Inicio sugerido para orientar el recorrido de naturaleza.",
                        "estimated_time": "30 minutos",
                        "tips": "Usa ropa cómoda para caminar.",
                    },
                    {
                        "order": 2,
                        "place": None,
                        "title": "Caminata por paisaje de sabana",
                        "description": "Parada libre para contemplar paisaje y tomar fotografías.",
                        "estimated_time": "1 hora",
                        "tips": "Evita dejar residuos durante el recorrido.",
                    },
                    {
                        "order": 3,
                        "place": "glamping-atardecer-llanero",
                        "title": "Cierre en Glamping Atardecer Llanero",
                        "description": "Final ficticio para descansar y observar el atardecer.",
                        "estimated_time": "1 hora y 30 minutos",
                        "tips": "Confirma disponibilidad si usas estos datos como demo.",
                    },
                ],
            },
        ]

        for item in route_data:
            route, was_created = Route.objects.update_or_create(
                destination=destination,
                slug=item["slug"],
                defaults={
                    "title": item["title"],
                    "route_type": item["route_type"],
                    "duration": item["duration"],
                    "difficulty": item["difficulty"],
                    "recommended_for": item["recommended_for"],
                    "short_description": item["short_description"],
                    "description": item["description"],
                    "is_featured": item["is_featured"],
                    "is_active": True,
                },
            )
            _count(created, updated, "routes", was_created)

            for stop_data in item["stops"]:
                place = places.get(stop_data["place"]) if stop_data["place"] else None
                _, stop_was_created = RouteStop.objects.update_or_create(
                    route=route,
                    order=stop_data["order"],
                    defaults={
                        "place": place,
                        "title": stop_data["title"],
                        "description": stop_data["description"],
                        "estimated_time": stop_data["estimated_time"],
                        "tips": stop_data["tips"],
                    },
                )
                _count(created, updated, "route_stops", stop_was_created)

    def _seed_experiences(self, destination, places, created, updated):
        # Experiencias ficticias de desarrollo. No representan oferta oficial.
        # Algunas coordenadas son aproximadas y se usan solo para validar el MVP.
        experience_data = [
            {
                "title": "Experiencia de cacao local",
                "slug": "experiencia-de-cacao-local",
                "place": "sabana-cafe-local",
                "experience_type": Experience.ExperienceType.GASTRONOMY,
                "duration": "2 horas",
                "recommended_for": "Visitantes interesados en sabores locales y cacao",
                "price_reference": "Consultar",
                "short_description": "Actividad ficticia para conocer sabores locales inspirados en cacao.",
                "description": (
                    "Experiencia semilla ficticia para validar actividades gastronomicas "
                    "por destino. No representa una oferta oficial ni una reserva activa."
                ),
                "requirements": "Llevar ropa comoda y disponibilidad para caminar distancias cortas.",
                "includes": "Orientacion local ficticia, degustacion demostrativa y conversacion cultural.",
                "not_includes": "No incluye transporte ni compras personales.",
                "meeting_point": "Sabana Cafe Local, punto ficticio de desarrollo",
                "latitude": "4.610820",
                "longitude": "-72.928340",
                "contact_name": "Operador ficticio de cacao",
                "contact_phone": "+57 300 300 0001",
                "contact_whatsapp": "+57 300 300 0001",
                "contact_email": "experiencias-demo@itaca.local",
                "website_url": "https://example.com/experiencias/cacao-local",
                "instagram_url": "https://www.instagram.com/",
                "is_featured": True,
            },
            {
                "title": "Caminata natural por la sabana",
                "slug": "caminata-natural-por-la-sabana",
                "place": None,
                "experience_type": Experience.ExperienceType.NATURE,
                "duration": "Medio dia",
                "recommended_for": "Personas interesadas en naturaleza y fotografia",
                "price_reference": "Depende del grupo",
                "short_description": "Caminata ficticia para validar experiencias de naturaleza local.",
                "description": (
                    "Actividad ficticia de desarrollo para presentar caminatas, puntos "
                    "de encuentro y contacto sin implementar calendario ni cupos."
                ),
                "requirements": "Usar zapatos comodos, llevar hidratacion y proteccion solar.",
                "includes": "Acompanamiento local ficticio y recomendaciones de paisaje.",
                "not_includes": "No incluye transporte, alimentacion ni seguro.",
                "meeting_point": "Punto rural ficticio de encuentro",
                "latitude": "4.616480",
                "longitude": "-72.936100",
                "contact_name": "Guia local ficticio",
                "contact_phone": "+57 300 300 0002",
                "contact_whatsapp": "+57 300 300 0002",
                "contact_email": "naturaleza-demo@itaca.local",
                "website_url": "",
                "instagram_url": "",
                "is_featured": True,
            },
            {
                "title": "Tarde familiar de piscina y descanso",
                "slug": "tarde-familiar-de-piscina-y-descanso",
                "place": "piscina-el-descanso",
                "experience_type": Experience.ExperienceType.FAMILY,
                "duration": "3 horas",
                "recommended_for": "Familias con ninos y grupos de amigos",
                "price_reference": "Desde $30.000",
                "short_description": "Pasadia ficticio para probar experiencias familiares por destino.",
                "description": (
                    "Experiencia ficticia asociada a un lugar del directorio para validar "
                    "la relacion opcional entre actividades y establecimientos."
                ),
                "requirements": "Llevar vestido de bano, toalla y elementos personales.",
                "includes": "Uso recreativo ficticio de zona de piscina.",
                "not_includes": "No incluye transporte ni consumos adicionales.",
                "meeting_point": "Piscina El Descanso, zona campestre ficticia",
                "latitude": "4.604880",
                "longitude": "-72.932670",
                "contact_name": "Anfitrion ficticio familiar",
                "contact_phone": "+57 300 300 0003",
                "contact_whatsapp": "+57 300 300 0003",
                "contact_email": "familias-demo@itaca.local",
                "website_url": "",
                "instagram_url": "https://www.instagram.com/",
                "is_featured": True,
            },
            {
                "title": "Sabores del llano en Itaca",
                "slug": "sabores-del-llano-en-itaca",
                "place": "restaurante-sabor-de-itaca",
                "experience_type": Experience.ExperienceType.CULTURE,
                "duration": "2 horas",
                "recommended_for": "Parejas, amigos y visitantes de primera vez",
                "price_reference": "Consultar",
                "short_description": "Actividad ficticia alrededor de comida local y memoria llanera.",
                "description": (
                    "Experiencia cultural ficticia para validar detalle, contacto, "
                    "lugar asociado y filtros por tipo de experiencia."
                ),
                "requirements": "Reservar previamente por WhatsApp en entornos de demostracion.",
                "includes": "Conversacion cultural ficticia y muestra gastronomica demostrativa.",
                "not_includes": "No incluye transporte ni productos para llevar.",
                "meeting_point": "Restaurante Sabor de Itaca, sector gastronomico ficticio",
                "latitude": "4.608430",
                "longitude": "-72.930920",
                "contact_name": "Anfitrion ficticio de sabores",
                "contact_phone": "+57 300 300 0004",
                "contact_whatsapp": "+57 300 300 0004",
                "contact_email": "sabores-demo@itaca.local",
                "website_url": "https://example.com/experiencias/sabores-llano",
                "instagram_url": "",
                "is_featured": False,
            },
        ]

        for item in experience_data:
            place = places.get(item["place"]) if item["place"] else None
            _, was_created = Experience.objects.update_or_create(
                destination=destination,
                slug=item["slug"],
                defaults={
                    "place": place,
                    "title": item["title"],
                    "experience_type": item["experience_type"],
                    "duration": item["duration"],
                    "recommended_for": item["recommended_for"],
                    "price_reference": item["price_reference"],
                    "short_description": item["short_description"],
                    "description": item["description"],
                    "requirements": item["requirements"],
                    "includes": item["includes"],
                    "not_includes": item["not_includes"],
                    "meeting_point": item["meeting_point"],
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                    "contact_name": item["contact_name"],
                    "contact_phone": item["contact_phone"],
                    "contact_whatsapp": item["contact_whatsapp"],
                    "contact_email": item["contact_email"],
                    "website_url": item["website_url"],
                    "instagram_url": item["instagram_url"],
                    "is_featured": item["is_featured"],
                    "is_active": True,
                },
            )
            _count(created, updated, "experiences", was_created)


def _count(created, updated, key, was_created):
    if was_created:
        created[key] += 1
        return

    updated[key] += 1
