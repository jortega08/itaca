# Ítaca

El viaje empieza aquí.

## Descripción

Ítaca es una plataforma turística colombiana multi-destino para descubrir destinos, experiencias, alojamientos, restaurantes, eventos y planes locales.

Villanueva, Casanare es el primer destino piloto. La arquitectura está preparada para crecer a múltiples ciudades y municipios de Colombia sin acoplar el producto a un único territorio.

## Estado funcional del MVP

El MVP cuenta actualmente con:

- Home global.
- Listado público de destinos.
- Página individual de destino con narrativa e identidad local.
- Directorio de lugares por destino.
- Landing comercial individual para lugares.
- Herramientas de promoción para landings de lugares.
- Analítica básica de landings comerciales.
- Tracking de contacto para lugares.
- Preparacion administrativa para Google Places API oficial.
- Mapa público por destino con Leaflet.
- Superlandings de eventos por destino con programación estructurada.
- Agenda contextual de eventos con selector diario, estados Hoy/Ahora/Después, actividades destacadas, cartel y recorridos textuales.
- Micro-landings de actividades navegables con recorridos textuales, GeoJSON y mapas Leaflet cuando existe geometría verificada.
- Operación editorial versionada para eventos reales, con importación idempotente y auditoría.
- Rutas y planes sugeridos por destino.
- Experiencias por destino.
- Solicitudes públicas de registro.
- Conversión manual de solicitudes a lugares inactivos.
- Panel interno de analítica administrativa básica.
- Datos semilla ficticios de desarrollo.
- Tests automatizados para los módulos principales.

## Stack

- Django
- Wagtail CMS
- PostgreSQL/PostGIS
- Django Templates
- HTMX preparado para interacciones progresivas
- Tailwind CSS
- Leaflet
- Docker

## Superlandings de eventos

Los eventos de Ítaca funcionan como guías completas de viaje.

Cada evento puede contener:

- hero editorial;
- programación por días;
- actividades y escenarios;
- información práctica;
- organización;
- fuentes;
- estado de verificación;
- lugares para comer;
- alojamientos;
- rutas;
- experiencias;
- contenido relacionado.

El objetivo no es solamente anunciar un evento, sino ayudar al visitante a organizar su viaje alrededor de él.

La landing del 36.º Festival Nacional de Colonias es el primer caso de guía viva completa: cuatro días de agenda, clasificación temporal dinámica, hitos destacados, cinco recorridos y noches principales agrupadas por jornada. Su card usa el póster oficial y la landing abre con una fotografía de Villanueva; la estructura es compartida por todas las landings y funciona aunque otros eventos no tengan recorridos, cartel detallado o imágenes propias.

## Operación editorial de eventos

Los eventos reales viven en `data/editorial/events/`, separados de la semilla ficticia `seed_itaca_base`. Cada lote JSON conserva fuentes, fecha de revisión, estado de verificación y nivel de completitud de la programación. Los assets autorizados pueden versionarse en `data/editorial/assets/` y declararse como `images.cover` o `images.hero`; el importador los sincroniza con media usando nombres estables por contenido.

```bash
python manage.py import_editorial_events data/editorial/events/2026-08-colombia-fiestas.json --dry-run
python manage.py import_editorial_events data/editorial/events/2026-08-colombia-fiestas.json
python manage.py audit_event_content
```

La guía completa está en `docs/EDITORIAL_EVENTS.md`.

## Micro-landings y recorridos de actividades

Las actividades con valor informativo propio pueden activar `has_detail_page` y publicar una URL dentro del evento. La página reúne fecha, hora, escenario, salida, llegada, distancia confirmada, notas y recorrido. `route_summary` conserva la explicación editorial; `route_geometry`, `start_location` y `end_location` solo almacenan geometrías WGS84 explícitamente verificadas.

El endpoint `recorrido.geojson` publica únicamente la línea, los extremos y los puntos de interés activos. Leaflet lo consume cuando hay `LineString`; sin geometría, la página mantiene un fallback textual deliberado. La guía operativa está en `docs/EVENT_ROUTES.md`.

## Home viva y descubrimiento inmediato

La portada de Ítaca funciona como un radar turístico nacional. Prioriza eventos que están ocurriendo, planes del fin de semana y eventos de los siguientes 30 días sin repetir contenido entre bloques.

La búsqueda global en `/buscar/` agrupa resultados activos de eventos, destinos, lugares, rutas y experiencias. La navegación territorial permite entrar directamente por región, departamento o destino sin exigir una secuencia jerárquica.

Cada destino puede registrar una de las seis regiones turísticas usadas por el producto: Andina, Caribe, Pacífica, Orinoquía, Amazonía e Insular.

## Identidad visual

Ítaca usa una identidad visual basada en:

- Logo oficial: `static/brand/LOGO_ITACA.svg`
- Títulos: Playfair Display
- Cuerpo/UI: DM Sans

La carpeta `static/brand/` contiene los assets oficiales de marca. El logo se integra en header y footer con el alt `Ítaca — El viaje empieza aquí`.

### Paleta oficial

- Azul profundo: `#0D2340`
- Terracota: `#C65A2E`
- Arena cálida: `#E7D7B6`
- Verde natural: `#2F684F`
- Oro suave: `#D4AF37`
- Blanco cálido: `#FAF7F2`
- Grafito: `#333333`

La marca global mantiene coherencia visual en navegación, botones, tarjetas y estados vacíos. Los destinos conservan sus colores propios como capa de acento local.

## SEO del MVP

El MVP incluye metadata SEO básica y avanzada en páginas públicas:

- Titles dinámicos.
- Meta descriptions.
- Canonical URLs.
- Open Graph.
- Twitter Cards.
- JSON-LD Schema.org básico.

Tipos principales usados:

- `WebSite` para home.
- `CollectionPage` para listados.
- `TouristDestination` para destinos.
- `LocalBusiness` para lugares.
- `Event` para eventos.
- `Article` para rutas.
- `TouristAttraction` o `Article` para experiencias.

La metadata se genera desde vistas server-rendered mediante helpers internos en `apps/core/seo.py`. No se incluyen analytics externo ni integraciones con buscadores en esta fase.

## Landing comercial y reputación centralizada

Cada lugar publicado en Ítaca puede funcionar como una landing comercial compartible.

La landing permite centralizar:

- Información del negocio.
- Contacto.
- Ubicación.
- Galería.
- Servicios.
- CTA principal.
- Enlaces comerciales.
- Reputación externa.

Ítaca puede mostrar fuentes externas como Google Maps, Tripadvisor, Booking.com, Facebook u otras plataformas mediante enlaces, ratings, conteos y resúmenes permitidos.

No se realiza scraping no autorizado. Las fuentes externas deben cargarse manualmente o mediante APIs/acuerdos permitidos.

La edición se realiza desde Django Admin. No existe edición pública por parte del negocio en esta fase.

## Herramientas de promoción de landings

Cada landing de lugar incluye herramientas para que el negocio comparta su perfil de Ítaca:

- Copiar enlace público.
- Compartir por WhatsApp.
- Compartir por Facebook.
- Compartir por X/Twitter.
- QR de la landing.
- Kit de promoción con textos sugeridos.

El kit de promoción es público, pero está marcado como `noindex` para no interferir con el SEO principal del lugar.

No existe todavía panel privado para negocios.

## Analítica de landings comerciales

Ítaca registra eventos básicos de uso de las landings comerciales:

- Vista de landing.
- Vista de QR.
- Vista del kit promocional.
- Copia de enlace.
- Compartidos por WhatsApp, Facebook y X/Twitter.

Esta analítica no usa cookies ni identifica usuarios. Se usa para medir el valor operativo de las landings para los negocios.

Los clics de contacto siguen registrándose por separado mediante `PlaceContactClick`.

## Preparacion para Google Places API

Itaca queda preparada para asociar lugares internos con perfiles oficiales de Google Maps sin consumir la API todavia.

Cada `Place` puede guardar de forma opcional:

- `google_place_id`.
- `google_maps_url`.
- `google_rating`.
- `google_review_count`.
- `google_last_synced_at`.
- `google_sync_enabled`.

La configuracion se controla por entorno con `GOOGLE_PLACES_API_KEY` y `GOOGLE_PLACES_ENABLED`, apagado por defecto. El admin permite cargar datos manuales y crear o actualizar una fuente externa Google en `PlaceExternalReviewSource` sin llamadas reales.

El comando `audit_google_places_readiness` audita cuantos lugares estan listos para una futura sincronizacion oficial.

No se realiza scraping, no se copian resenas completas y no se consumen APIs automaticamente en esta fase. La guia completa esta en `docs/GOOGLE_PLACES.md`.

## Sitemap y robots.txt

El MVP expone:

- `/sitemap.xml` — Sitemap XML con páginas públicas indexables.
- `/robots.txt` — Reglas básicas para crawlers.

El sitemap incluye:

- Home.
- Destinos activos.
- Secciones públicas de destino.
- Lugares activos.
- Eventos activos.
- Micro-landings activas de actividades navegables.
- Rutas activas.
- Experiencias activas.

No incluye:

- Admin.
- Endpoints JSON internos.
- Endpoints GeoJSON de recorridos.
- Rutas de tracking de contacto.
- Endpoints QR de landings.
- Kits promocionales `noindex`.

## Analítica administrativa

El MVP incluye un panel interno de analítica básica en:

- `/admin-analytics/`

El acceso está restringido a usuarios staff.

El panel muestra:

- Resumen de destinos, lugares, eventos, rutas y experiencias.
- Solicitudes públicas recibidas.
- Solicitudes pendientes y convertidas.
- Clics de contacto registrados en lugares.
- Eventos operativos de landings comerciales.
- Ranking de landings comerciales más contactadas.
- Ranking de landings comerciales más vistas.
- Solicitudes recientes.

## Preparación para producción

Consultar `docs/DEPLOYMENT.md` para variables de entorno, base PostgreSQL/PostGIS, `collectstatic`, configuración del dominio del `Site`, healthcheck y checklist operativo.

## Media files en producción

El proyecto soporta almacenamiento externo compatible con S3/R2 para imágenes subidas desde admin.

Ver `docs/DEPLOYMENT.md` para configuración.

En desarrollo se mantiene media local.

## Integración continua

El proyecto incluye un workflow de GitHub Actions en:

- `.github/workflows/ci.yml`

El pipeline valida:

- Dependencias Python.
- Dependencias Node.
- Compilación CSS.
- JavaScript del mapa.
- Checks de Django.
- Tests completos.
- Migraciones pendientes.

El CI usa PostgreSQL/PostGIS para mantener compatibilidad con GeoDjango.

## Staging

El proyecto incluye un script de arranque para staging/producción:

```bash
sh scripts/start.sh
```

La guía completa está en:

- `docs/DEPLOYMENT.md`
- `docs/STAGING_CHECKLIST.md`

## Instalación local

1. Copia las variables de entorno:

   ```bash
   cp .env.example .env
   ```

2. Levanta los servicios:

   ```bash
   docker compose up --build
   ```

3. Ejecuta migraciones:

   ```bash
   docker compose exec web python manage.py migrate
   ```

4. Crea un superusuario:

   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

5. Carga datos semilla:

   ```bash
   docker compose exec web python manage.py seed_itaca_base
   ```

6. Visita la aplicación:

   - Home pública: http://localhost:8000/
   - Admin Wagtail: http://localhost:8000/admin/
   - Admin Django: http://localhost:8000/django-admin/

> Nota: el proyecto usa GeoDjango/PostGIS. En desarrollo se recomienda Docker porque la imagen instala GDAL, GEOS y PROJ. Si se ejecuta directamente en Windows, esas librerías nativas deben estar instaladas y visibles para Python.

## Variables de entorno

El archivo `.env.example` incluye las variables mínimas para desarrollo:

```env
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DATABASE_URL=postgis://itaca:itaca@db:5432/itaca
CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
WAGTAILADMIN_BASE_URL=http://localhost:8000
GOOGLE_PLACES_API_KEY=
GOOGLE_PLACES_ENABLED=False
```

El archivo `.env` real no debe versionarse.

## Comandos principales

```bash
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seed_itaca_base
docker compose exec web python manage.py audit_google_places_readiness
docker compose exec web python manage.py test
npm run build:css
```

Comandos útiles adicionales:

```bash
npm install
npm run dev:css
node --check static/js/place-map.js
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
```

## Cargar datos semilla

Para cargar datos iniciales de desarrollo:

```bash
docker compose exec web python manage.py seed_itaca_base
```

El comando crea o actualiza de forma idempotente:

- Destino piloto Villanueva, Casanare.
- Categorías base.
- Servicios base.
- Lugares ficticios con coordenadas aproximadas.
- Eventos ficticios.
- Rutas ficticias con paradas.
- Experiencias ficticias.

Los datos semilla son solo para desarrollo y validación visual. No representan establecimientos, programación ni oferta turística oficial.

## Rutas públicas principales

- `/` — Home global de Ítaca.
- `/destinos/` — Listado público de destinos activos.
- `/destinos/<slug>/` — Página individual de destino.
- `/destinos/<slug>/lugares/` — Directorio público de lugares activos por destino.
- `/destinos/<slug>/lugares/<place_slug>/` — Página individual de lugar.
- `/destinos/<slug>/lugares/<place_slug>/contacto/<click_type>/` — Redirección con tracking de contacto.
- `/destinos/<slug>/lugares/<place_slug>/qr/` — QR PNG generado bajo demanda para la landing.
- `/destinos/<slug>/lugares/<place_slug>/promocion/` — Kit promocional público marcado como `noindex`.
- `/destinos/<slug>/lugares/<place_slug>/promocion/evento/` — Endpoint JSON para eventos promocionales básicos.
- `/destinos/<slug>/mapa/` — Mapa público de lugares por destino.
- `/destinos/<slug>/mapa/puntos/` — Endpoint JSON interno para puntos del mapa.
- `/destinos/<slug>/eventos/` — Listado público de eventos por destino.
- `/destinos/<slug>/eventos/<event_slug>/` — Página individual de evento.
- `/destinos/<slug>/rutas/` — Listado público de rutas y planes sugeridos por destino.
- `/destinos/<slug>/rutas/<route_slug>/` — Página individual de ruta o plan sugerido.
- `/destinos/<slug>/experiencias/` — Listado público de experiencias por destino.
- `/destinos/<slug>/experiencias/<experience_slug>/` — Página individual de experiencia.
- `/registrar-negocio/` — Formulario público global para solicitar aparecer en Ítaca.
- `/destinos/<slug>/registrar-negocio/` — Formulario público preasociado a un destino.
- `/registrar-negocio/gracias/` — Confirmación de solicitud recibida.

Tipos válidos de tracking de contacto:

- `whatsapp`
- `phone`
- `map`
- `website`
- `instagram`
- `facebook`

## Administración

- Wagtail está disponible en `/admin/` para gestión editorial.
- Django admin está disponible en `/django-admin/` para administración técnica.
- La analítica administrativa básica está disponible en `/admin-analytics/` para usuarios staff.
- Los destinos, lugares, eventos, rutas, experiencias y solicitudes se gestionan desde el admin.

## Flujo de solicitudes

Las solicitudes públicas (`BusinessSubmission`) no se publican automáticamente.

1. Una persona envía una solicitud desde `/registrar-negocio/` o desde una ruta contextual de destino.
2. La solicitud entra en estado `pending`.
3. El equipo revisa la información desde el administrador.
4. Una solicitud revisada puede convertirse manualmente en un `Place`.
5. El lugar creado queda inicialmente como:

- `is_active=False`
- `is_verified=False`
- `is_featured=False`

Esto permite que el administrador revise y complete la ficha antes de publicarla.

## Testing

Suite principal del MVP:

```bash
docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput
```

Validaciones complementarias:

```bash
npm run build:css
node --check static/js/place-map.js
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
```

El checklist funcional del MVP está documentado en `docs/CHECKLIST_MVP.md`.

## Advertencias conocidas

Actualmente `manage.py check` reporta warnings no bloqueantes asociados a compatibilidad futura entre Wagtail/treebeard. No impiden ejecución ni pruebas del MVP. Se revisarán en una fase de actualización de dependencias.

`npm run build:css` puede mostrar un aviso de Browserslist sobre `caniuse-lite`. En la Fase 15 se ejecutó `npx update-browserslist-db@latest`; el comando reportó que `caniuse-lite` estaba actualizado y que no había cambios de navegadores objetivo. El aviso no bloquea la compilación.

## Próximas fases sugeridas

- Endurecimiento de despliegue y configuración productiva.
- Revisión de dependencias Wagtail/treebeard cuando exista una actualización segura.
- Panel público para negocios.
- Autenticación pública.
- Reservas, pagos, reviews y favoritos.
- Analítica ampliada por eventos, rutas y experiencias.

## Estructura del proyecto

- `apps/`: aplicaciones Django del dominio turístico.
- `apps/core/`: home global y páginas generales.
- `apps/destinations/`: destinos e identidad local.
- `apps/places/`: lugares, categorías, servicios, mapa y tracking de contacto.
- `apps/events/`: eventos asociados a destinos.
- `apps/routes/`: rutas turísticas o planes sugeridos.
- `apps/experiences/`: experiencias locales y actividades.
- `apps/analytics/`: métricas propias de interacción.
- `apps/submissions/`: formularios públicos para registros y sugerencias.
- `config/settings/`: configuración separada por entorno.
- `templates/`: templates Django server-rendered.
- `static/`: entrada y salida de Tailwind, JavaScript y assets.
- `docs/`: decisiones técnicas, changelog y checklist del MVP.

## Estado actual

Fase 30 optimizada: operación editorial de eventos reales y superlanding contextual del Festival Nacional de Colonias.
