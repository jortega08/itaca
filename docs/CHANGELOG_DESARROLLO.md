# Changelog de desarrollo — Ítaca

## 2026-08-12 — Fase 31 — Micro-landings de actividades y mapas interactivos de recorridos

### Modelos y administración

- `EventProgramItem` incorpora `has_detail_page`, `route_geometry`, `start_location`, `end_location`, `route_distance_km` y `route_notes` sin alterar los campos editoriales de texto.
- Se crea `EventProgramPoint` con doce tipos de punto, geometría `Point`, orden y publicación independiente.
- Django Admin agrupa landing pública, recorrido y geometría, reutiliza widgets GIS y administra puntos inline o desde su listado propio.
- La migración `events.0005` crea los campos espaciales y el modelo de puntos en SRID 4326.

### Micro-landings, GeoJSON y mapa

- La URL territorial de actividad valida destino, evento, día, actividad, slug y estados activos antes de responder.
- La nueva plantilla ofrece breadcrumb, hero compacto, datos prácticos, salida, llegada, distancia, notas, recorrido textual y navegación de regreso.
- El endpoint `recorrido.geojson` entrega únicamente `FeatureCollection` público con línea, extremos y puntos activos; incluye `X-Robots-Tag: noindex`.
- `event-route-map.js` renderiza GeoJSON con Leaflet/OpenStreetMap, ajusta bounds, diferencia salida/llegada/puntos mediante texto y forma, escapa popups y conserva fallback ante errores.
- El sitemap incluye micro-landings navegables y excluye GeoJSON.

### Festival Nacional de Colonias

- Cabalgata Femenina, Desfile Institucional de Trajes Típicos y de Comerciantes, Desfile de Carrozas, Gran Cabalgata General y Cabalgata de Caballos Inflables y Botargas activan micro-landing.
- Cabalgata Femenina conserva la distancia confirmada de 6,2 km, el recorrido textual completo y la nota de bebederos sin ubicaciones inferidas.
- Todas las geometrías y puntos de Colonias permanecen nulos o vacíos: no se geocodificaron calles ni se dibujaron líneas desde material gráfico.

### Importación, tests y documentación

- El importador acepta GeoJSON estándar, valida WGS84, rechaza tipos y coordenadas inválidas y sincroniza puntos idempotentemente.
- Se agregan pruebas de modelos GIS, acceso público, SEO, CTA, GeoJSON, puntos activos, sitemap, validación editorial e idempotencia de Colonias.
- Se crea `docs/EVENT_ROUTES.md` y se actualizan README, decisiones técnicas y guía editorial.
- Revisión visual registrada para Desfile de Carrozas y Cabalgata Femenina en 1440×900 y 390×844; el mapa se valida por fixture/test ficticio, nunca con contenido real de Colonias.

### Pendiente geográfico

- Las cinco actividades de Colonias seguirán mostrando fallback textual hasta recibir geometrías GIS verificadas y, cuando aplique, ubicaciones exactas de puntos públicos.

## 2026-08-12 — Optimización premium de la landing de Colonias

### Contenido y experiencia

- La card de Colonias incorpora el póster oficial completo con un fondo derivado de la misma pieza para respetar su proporción vertical sin recortes agresivos.
- El hero de la landing usa una fotografía panorámica de Villanueva, Casanare, con texto alternativo contextual y prioridad de carga.
- El 36.º Festival Nacional de Colonias pasa de una agenda mínima a cuatro días y quince bloques estructurados a partir de la programación proporcionada.
- La landing incorpora navegación interna, selector diario server-rendered y prioridad automática para la fecha actual.
- El bloque `Hoy` clasifica dinámicamente actividades en ahora, en unas horas, más tarde, sin hora exacta y finalizadas, incluido soporte para noches que terminan al día siguiente.
- Siete módulos destacados cubren cabalgatas, desfiles, apertura oficial y las noches de Silvestre Dangond y Eddy Herrera.
- Cinco recorridos muestran fecha, hora, salida, llegada y resumen textual sin inventar geometrías ni mapas.
- El cartel fuerte se organiza por viernes, sábado y domingo; información práctica y fuentes ganan jerarquía editorial.

### Arquitectura

- Los lotes editoriales admiten `images.cover` e `images.hero`; el importador valida rutas locales, limita formatos y sincroniza archivos idempotentes mediante hash de contenido.
- `EventProgramItem` agrega `slug`, `start_point`, `end_point` y `route_summary`, con slug único por día.
- El importador prioriza el slug editorial de la actividad y mantiene el fallback por día, hora, título y escenario.
- La experiencia permanece server-rendered; no incorpora asistencia, heatmap, geolocalización, clima, cuentas ni agenda personal.

### Calidad

- Se agregaron pruebas para cuatro días, selector, contexto Hoy/Ahora/Después, destacados, recorridos, nota de carrozas, campos opcionales, selección diferenciada de póster/hero e idempotencia.
- La programación queda `complete` y la verificación permanece `needs_review` hasta contar con una URL primaria oficial directa.

## 2026-08-12 — Fase 30 — Operación editorial y primera carga de eventos reales

### Cambios realizados

- Se agregó `EventSource` para registrar varias fuentes con tipo, alcance, carácter oficial y fechas separadas de publicación y revisión.
- `Event.program_status` distingue programación desconocida, parcial y completa; la superlanding avisa cuando la agenda está en actualización.
- Se creó un importador JSON con validación previa, `--dry-run`, actualizaciones parciales, reemplazo explícito de agenda e idempotencia.
- Se incorporó una auditoría read-only de fuentes, verificación, programación y frescura editorial.
- La administración permite revisar fuentes inline y filtrar programación, verificación y ausencia de fuente oficial.
- Las fuentes múltiples aparecen en la superlanding como oficiales o informativas, con su propia fecha de revisión.

### Primera carga editorial

- 36.º Festival Nacional de Colonias: `needs_review`, programación parcial y dos horarios respaldados por publicaciones específicas.
- Fiesta del Maíz 2026: información general verificada y cartel sin horarios inventados.
- 35.º Festival Nacional del Pasillo Colombiano: información general verificada y agenda parcial.
- XV Festival Fortaleza Rock: información verificada, dos días y veinte actividades de la agenda oficial completa.

### Archivos y migración

- Se crearon `data/editorial/events/2026-08-colombia-fiestas.json`, `import_editorial_events.py`, `audit_event_content.py`, `docs/EDITORIAL_EVENTS.md`, pruebas editoriales y `events.0003`.
- `seed_itaca_base` permanece sin eventos reales y no se descargaron imágenes ni se crearon lugares o negocios ficticios para los nuevos destinos.

### Tests y advertencias

- Se cubren modelos de fuente, validaciones, dry-run, reimportación, actualización no destructiva, reemplazo explícito, los cuatro eventos y clasificación automática en HOME.
- Colonias sigue pendiente de una fuente oficial primaria directa; los datos sin horario confirmado permanecen fuera de la agenda.

## 2026-08-12 — Fase 29 — Home viva, descubrimiento inmediato y navegación territorial

### Cambios realizados

- La home se convirtió en un radar temporal con búsqueda principal, eventos en curso, agenda de fin de semana y próximos 30 días sin duplicados.
- Se agregaron destinos con actividad, acceso directo a seis regiones colombianas y navegación superior plana.
- Se creó búsqueda global agrupada para eventos, destinos, lugares, rutas y experiencias activas.
- El listado de destinos ahora combina filtros por texto, región y departamento.
- La semilla ficticia usa fechas relativas para demostrar estados en curso, fin de semana y próximos.

### Modelos

- `Destination.region` incorpora choices para Andina, Caribe, Pacífica, Orinoquía, Amazonía e Insular.
- `EventQuerySet.overlapping()` centraliza la intersección segura de rangos, incluidos eventos de un solo día.

### Archivos creados

- `apps/core/dates.py`
- `apps/destinations/migrations/0002_destination_region.py`
- `templates/core/search_results.html`
- `templates/core/partials/search_group.html`

### Archivos modificados

- `apps/core/views.py`, `apps/core/urls.py`, `apps/core/tests.py`
- `apps/destinations/models.py`, `admin.py`, `views.py`, `tests.py`
- `apps/events/models.py`
- `apps/core/management/commands/seed_itaca_base.py`
- `templates/core/home.html`, `templates/base.html`
- `templates/destinations/destination_list.html` y tarjeta de destino
- `templates/events/partials/event_card.html`
- `README.md`, `docs/DECISIONES_TECNICAS.md`, `docs/CHANGELOG_DESARROLLO.md`

### Migraciones

- `destinations.0002_destination_region` agrega el atributo territorial opcional.

### Tests

- Se cubren límites de lunes a domingo, solapamiento de eventos, prioridades sin duplicados, seis regiones, búsqueda activa/noindex, filtros combinados e idempotencia temporal de la semilla.
- La regresión completa ejecuta 246 tests satisfactoriamente.

### Rendimiento

- Las consultas de home y búsqueda limitan resultados y usan `select_related`, agregaciones y listas acotadas; una búsqueda vacía no consulta los catálogos.

### Revisión visual

- Se revisaron home, agenda, cards, regiones, búsqueda y filtros en 1440×900, 768×1024 y 390×844, sin overflow horizontal ni errores de consola.

### Pendientes

- Clima, geolocalización automática, búsqueda avanzada, itinerarios, navegación nacional ampliada y Fase 30 permanecen fuera de alcance.

## 2026-08-11 — Fase 28 — Superlanding de eventos y programación estructurada

### Cambios realizados

- La ficha pública de evento evolucionó a una superlanding turística con hero editorial, estado temporal, franja esencial, navegación interna y CTA contextual.
- Se agregó programación server-rendered por días, actividades, horarios, artistas, categorías, escenarios y enlaces de ubicación.
- Se incorporaron bloques de información general, recomendaciones antes de ir, llegada, compartir y trazabilidad editorial.
- La landing conecta lugares gastronómicos, alojamientos, rutas, experiencias y otros lugares activos del mismo destino.
- El listado muestra imagen editorial, destino, estado temporal y verificación, manteniendo próximos antes del archivo histórico.
- Se mejoraron title, description, Open Graph y JSON-LD `Event` sin inventar precios, disponibilidad, artistas ni ratings.
- El admin quedó organizado por bloques editoriales y permite gestionar días desde el evento y actividades desde cada día.
- La semilla ficticia incluye una demostración idempotente de tres días y diez actividades.

### Modelos

- `Event` incorpora presentación editorial, costo conocido/desconocido, información práctica, entradas, fuentes y estado de verificación.
- `EventDay` representa cada fecha activa de una programación y valida que pertenezca al rango del evento.
- `EventProgramItem` representa actividades individuales, con horario, escenario libre, `PointField` y relación opcional con `Place`.
- `EventQuerySet` ofrece helpers `active()`, `upcoming()` y `ongoing()`.

### Archivos creados

- `apps/events/migrations/0002_event_accessibility_info_event_hero_image_and_more.py`

### Archivos modificados

- `apps/events/models.py`
- `apps/events/admin.py`
- `apps/events/views.py`
- `apps/events/tests.py`
- `templates/events/event_detail.html`
- `templates/events/event_list.html`
- `templates/events/partials/event_card.html`
- `templates/base.html`
- `apps/core/management/commands/seed_itaca_base.py`
- `static/src/input.css`
- `static/css/output.css`
- `static/js/site.js`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- Se creó y aplicó `events.0002` para los campos editoriales y los modelos de programación.

### Tests

- Se cubren pertenencia y orden de días/actividades, validación de fechas, visibilidad pública, estados temporales, verificación, fuente, recomendaciones por destino, SEO, evento finalizado e idempotencia de la semilla.
- La suite específica de eventos ejecuta 30 tests y la regresión completa ejecuta 227 tests, todos satisfactorios.

### Revisión visual

- Se revisó la landing ficticia en desktop y mobile, incluidos hero, timeline, recomendaciones, compartir y fuente.

### Pendientes

- Clima real, itinerarios automáticos, reservas, pagos y carga de eventos reales siguen fuera de alcance.
- Se mantienen los dos warnings conocidos de compatibilidad futura Wagtail/treebeard.

## 2026-06-30 — Fase 27 — Preparacion para integracion oficial con Google Places API

### Cambios realizados

- Se agregaron campos opcionales de Google en `Place`: `google_place_id`, `google_maps_url`, `google_rating`, `google_review_count`, `google_last_synced_at` y `google_sync_enabled`.
- Se agregaron variables de entorno `GOOGLE_PLACES_API_KEY` y `GOOGLE_PLACES_ENABLED`, apagadas por defecto.
- Se creo el helper `apps/places/google_places.py` con utilidades sin llamadas reales a Google.
- Se actualizo Django Admin para editar campos Google y crear/actualizar una fuente externa Google desde datos manuales del lugar.
- Se creo el comando `audit_google_places_readiness` para auditar preparacion sin consumir API.
- Se agregaron tests de modelo, helper, accion admin y comando de auditoria.
- Se documento la estrategia futura de integracion oficial sin scraping ni copia masiva de resenas.

### Archivos creados

- `apps/places/google_places.py`
- `apps/core/management/commands/audit_google_places_readiness.py`
- `apps/places/migrations/0005_place_google_last_synced_at_place_google_maps_url_and_more.py`
- `docs/GOOGLE_PLACES.md`

### Archivos modificados

- `.env.example`
- `.env.production.example`
- `apps/places/models.py`
- `apps/places/admin.py`
- `apps/places/tests.py`
- `apps/core/tests.py`
- `config/settings/base.py`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `docs/DEPLOYMENT.md`

### Migraciones

- `places.0005_place_google_last_synced_at_place_google_maps_url_and_more` creada para campos Google opcionales en `Place`.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations places`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py audit_google_places_readiness`
- `docker compose exec web python manage.py test apps.places apps.core --noinput`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py showmigrations places`
- `python -m py_compile apps/places/google_places.py apps/core/management/commands/audit_google_places_readiness.py`

### Pendientes o advertencias

- `manage.py check`, `makemigrations` y tests mantienen los warnings no bloqueantes conocidos de `treebeard.E001`.
- No se implementaron llamadas reales a Google Places API, sincronizacion automatica, scraping, copia de resenas, tareas programadas, pagos, reservas, reviews propias ni login publico.

## 2026-06-29 — Fase 26 — Analítica de landings comerciales

### Cambios realizados

- Se agregó el modelo `PlaceLandingEvent` para registrar eventos operativos de landings comerciales.
- Se creó el helper `track_landing_event` para registrar eventos sin bloquear la carga de landing, QR o kit promocional.
- Se registran vistas de landing, vistas del kit promocional y visualizaciones de QR.
- Se creó el endpoint público `/destinos/<destination_slug>/lugares/<place_slug>/promocion/evento/` para acciones de copiar enlace y compartir.
- Se actualizó el JavaScript público para enviar eventos de copiar enlace, compartir por WhatsApp, Facebook y X/Twitter en segundo plano.
- Se registró `PlaceLandingEvent` en Django Admin como modelo de solo lectura.
- Se agregó al dashboard interno el bloque “Analítica de landings comerciales” con totales por evento y ranking de landings más vistas.
- Se mantuvo separado el tracking de contactos existente en `PlaceContactClick`.
- Se agregaron tests de modelo, tracking de vistas, endpoint promocional y dashboard.
- Se documentó que esta analítica no usa cookies, identificación de usuarios ni analytics externo.

### Archivos creados

- `apps/places/analytics.py`
- `apps/places/migrations/0004_placelandingevent.py`

### Archivos modificados

- `apps/places/models.py`
- `apps/places/admin.py`
- `apps/places/views.py`
- `apps/places/urls.py`
- `apps/places/tests.py`
- `apps/analytics/views.py`
- `apps/analytics/tests.py`
- `templates/places/place_detail.html`
- `templates/places/place_promotion_kit.html`
- `templates/analytics/dashboard.html`
- `static/css/output.css`
- `static/js/site.js`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- `places.0004_placelandingevent` aplicada correctamente.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations places`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.places apps.analytics --noinput`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `npm run build:css`
- `node --check static/js/site.js`
- `node --check static/js/place-map.js`

### Pendientes o advertencias

- `manage.py check`, tests y verificación de migraciones mantienen los warnings no bloqueantes conocidos de `treebeard.E001`.
- `npm run build:css` mantiene el aviso no bloqueante conocido de Browserslist/caniuse-lite.
- No se implementó Google Analytics, PostHog, Plausible ni analytics externo.
- No se implementaron cookies, identificación de usuarios, fingerprinting, login público, panel de negocios, pagos, reservas, reviews propias ni favoritos.

## 2026-06-29 — Fase 25 — Herramientas de promoción para la landing del lugar

### Cambios realizados

- Se agregó un bloque público de compartir dentro de la landing de lugar con copiar enlace, WhatsApp, Facebook, X/Twitter, QR y kit de promoción.
- Se creó el endpoint público `/destinos/<destination_slug>/lugares/<place_slug>/qr/` para generar un QR PNG bajo demanda apuntando a la landing pública del lugar.
- Se creó la página pública `/destinos/<destination_slug>/lugares/<place_slug>/promocion/` como kit promocional con URL, QR y textos sugeridos para WhatsApp Business, redes, bio e historias/publicaciones.
- Se agregó soporte `noindex,follow` en `base.html` para páginas auxiliares no indexables.
- Se actualizaron robots.txt y tests para mantener QR y kit promocional fuera de indexación.
- Se agregó JavaScript progresivo para copiar enlaces y textos sugeridos sin librerías externas.
- Se ajustó el dashboard de analítica para hablar de landings comerciales más contactadas usando los clics de contacto existentes.
- Se agregó `qrcode[pil]` como dependencia ligera para generar QR sin servicios externos.
- Se agregaron tests de QR, kit promocional, bloque de compartir, URLs sociales, robots, sitemap y dashboard.

### Archivos creados

- `templates/places/place_promotion_kit.html`

### Archivos modificados

- `apps/places/views.py`
- `apps/places/urls.py`
- `apps/places/tests.py`
- `apps/core/views.py`
- `apps/core/tests.py`
- `apps/analytics/views.py`
- `apps/analytics/tests.py`
- `requirements/base.txt`
- `templates/base.html`
- `templates/places/place_detail.html`
- `templates/analytics/dashboard.html`
- `static/css/output.css`
- `static/js/site.js`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No aplica.

### Comandos ejecutados

- `node --check static/js/site.js`
- `node --check static/js/place-map.js`
- `npm run build:css`
- `docker compose ps`
- `docker compose build web`
- `docker compose up -d web`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.places apps.core apps.analytics --noinput`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker build --build-arg REQUIREMENTS_FILE=production.txt -t itaca:phase25-check .`

### Pendientes o advertencias

- `manage.py check`, tests y verificación de migraciones mantienen los warnings no bloqueantes conocidos de `treebeard.E001`.
- `npm run build:css` mantiene el aviso no bloqueante conocido de Browserslist/caniuse-lite.
- No se implementó login público, panel de negocios, pagos, reservas, reviews propias, favoritos ni tracking de visitas.
- El kit promocional es público y solo muestra información ya visible o textos sugeridos; la edición sigue restringida al admin.

## 2026-06-29 — Fase 24 — Landing comercial con reputación centralizada

### Cambios realizados

- Se agregaron campos opcionales de personalización comercial al modelo `Place`.
- Se creó `PlaceHighlight` para gestionar destacados comerciales controlados por lugar.
- Se creó `PlaceExternalReviewSource` para centralizar fuentes externas de reputación sin scraping.
- Se actualizó Django Admin con fieldsets de landing, identidad visual, CTA, enlaces comerciales y fuentes externas.
- Se agregó inline de destacados comerciales dentro del admin de lugares.
- Se agregó inline de fuentes externas de reputación con aviso administrativo sobre no copiar reseñas completas sin autorización.
- Se rediseñó `place_detail.html` como landing comercial dentro de la marca Ítaca.
- Se agregó sección de “Reputación en internet” con plataforma, rating, conteo, resumen, actualización y enlace a la fuente original.
- Se agregaron CTA principal con fallback, acciones rápidas visibles y enlace para compartir por WhatsApp.
- Se enriqueció el SEO del detalle de lugar con titulares, intro e imagen hero cuando existen.
- Se actualizó la tarjeta pública de lugar para usar `landing_headline` como apoyo comercial.
- Se enriqueció la semilla de `Sabana Café Local` y `Restaurante Sabor de Ítaca` con datos ficticios de landing, destacados y fuentes externas idempotentes.
- Se agregaron tests básicos de modelo, vista, CTA, compartir, SEO, fuentes externas y semilla.

### Archivos creados

- `apps/places/migrations/0002_place_brand_accent_color_place_brand_primary_color_and_more.py`
- `apps/places/migrations/0003_placeexternalreviewsource.py`

### Archivos modificados

- `apps/places/models.py`
- `apps/places/admin.py`
- `apps/places/views.py`
- `apps/places/tests.py`
- `apps/core/tests.py`
- `apps/core/management/commands/seed_itaca_base.py`
- `templates/places/place_detail.html`
- `templates/places/partials/place_card.html`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- `places.0002_place_brand_accent_color_place_brand_primary_color_and_more` aplicada correctamente.
- `places.0003_placeexternalreviewsource` aplicada correctamente.

### Comandos ejecutados

- `docker compose ps`
- `docker compose exec web python manage.py makemigrations places`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py seed_itaca_base`
- `docker compose exec web python manage.py seed_itaca_base` (segunda ejecución idempotente)
- `docker compose exec web python manage.py test apps.places apps.core --noinput`
- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/lugares/restaurante-sabor-de-itaca/`

### Pendientes o advertencias

- `manage.py check`, tests y migraciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.
- `npm run build:css` mantiene el aviso no bloqueante conocido de Browserslist/caniuse-lite.
- No se implementó constructor libre de páginas, panel público para negocios, pagos, reservas internas, reviews ni favoritos.
- No se implementaron integraciones reales con Google Places, Tripadvisor, Booking, Facebook ni otras APIs externas.
- No se implementó scraping, importación automática ni copia masiva de comentarios externos.
- `menu_url` y `video_url` se muestran como enlaces externos; no se embeben videos ni se descarga contenido externo.

## 2026-06-29 — Fase 22 — Preparación de staging y scripts de arranque

### Cambios realizados

- Se creó `scripts/start.sh` como script portable para migraciones, collectstatic y Gunicorn.
- Se actualizó el `Dockerfile` para usar el script de arranque como `CMD` productivo.
- Se mantuvo `docker-compose.yml` como flujo local porque sobrescribe el comando con `runserver`.
- Se agregó validación sintáctica del script en el workflow de CI.
- Se documentaron comandos de start/release para proveedores que separan fases de despliegue.
- Se agregaron variables mínimas de staging y checklist operativo.
- Se confirmó la alineación de Python 3.13 entre Dockerfile, CI y documentación.

### Archivos creados

- `scripts/start.sh`
- `docs/STAGING_CHECKLIST.md`

### Archivos modificados

- `Dockerfile`
- `.github/workflows/ci.yml`
- `README.md`
- `docs/DEPLOYMENT.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No aplica.

### Comandos ejecutados

- `sh -n scripts/start.sh` (no disponible en PowerShell local)
- `docker run --rm -v "${PWD}:/app" -w /app alpine:3.20 sh -n scripts/start.sh`
- `npm run build:css`
- `node --check static/js/place-map.js`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose build web`
- `docker build --build-arg REQUIREMENTS_FILE=production.txt -t itaca:staging-check .`
- `docker image inspect itaca:staging-check --format '{{json .Config.Cmd}}'`

### Pendientes o advertencias

- No se implementó despliegue automático ni se agregaron secrets reales.
- `chmod +x scripts/start.sh` no está disponible en PowerShell; el comando documentado usa `sh scripts/start.sh`.
- `npm run build:css` mantiene el aviso no bloqueante conocido de Browserslist/caniuse-lite.
- `manage.py check`, tests y migraciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.

## 2026-06-29 — Fase 21 — CI básico con GitHub Actions

### Cambios realizados

- Se creó un workflow de GitHub Actions para validar el proyecto en push y pull request.
- Se configuró un servicio PostgreSQL/PostGIS para mantener compatibilidad con GeoDjango.
- Se agregó instalación de dependencias del sistema, Python y Node dentro del pipeline.
- Se incluyó compilación CSS con Tailwind y validación sintáctica de `static/js/place-map.js`.
- Se incluyeron `manage.py check`, tests completos y verificación de migraciones pendientes.
- Se documentó el CI en README y decisiones técnicas.

### Archivos creados

- `.github/workflows/ci.yml`

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No aplica.

### Comandos ejecutados

- `npm run build:css`
- `node --check static/js/place-map.js`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- No se implementó despliegue automático ni se agregaron secrets reales.
- El CI puede mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.
- `npm run build:css` mantiene el aviso no bloqueante conocido de Browserslist/caniuse-lite.

## 2026-06-29 — Fase 20 — Almacenamiento persistente de media con S3/R2

### Cambios realizados

- Se agregó `django-storages[boto3]` a los requirements de producción para soportar backends S3 compatibles.
- Se configuró `USE_S3_MEDIA` en `config/settings/production.py` para activar media externo solo por variable de entorno.
- Se mantuvo WhiteNoise para archivos estáticos y se cambió únicamente el storage `default` de media cuando S3/R2 está activo.
- Se agregaron variables de entorno de ejemplo para Cloudflare R2, AWS S3, MinIO u otro proveedor compatible.
- Se documentó en despliegue cómo configurar media persistente y cuándo se mantiene media local.
- Se actualizó README y decisiones técnicas con la separación entre static files y media files.

### Archivos creados

- No aplica.

### Archivos modificados

- `.env.production.example`
- `README.md`
- `docs/DEPLOYMENT.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `config/settings/production.py`
- `requirements/production.txt`

### Migraciones

- No aplica.

### Comandos ejecutados

- `python -m py_compile config\settings\production.py`
- `docker compose exec web python manage.py check`
- `docker compose exec -e DJANGO_SETTINGS_MODULE=config.settings.production web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose build web`
- `docker build --build-arg REQUIREMENTS_FILE=production.txt -t itaca:phase20-production-check .`
- `docker run --rm ... -e USE_S3_MEDIA=True itaca:phase20-production-check python manage.py check`
- `docker run --rm ... -e USE_S3_MEDIA=True itaca:phase20-production-check python -c "import django; ..."`

### Pendientes o advertencias

- No se configuró un proveedor real ni credenciales reales.
- `USE_S3_MEDIA=False` mantiene media local; en proveedores con filesystem efímero esto no es persistente.
- No se migraron archivos existentes ni se configuró CDN avanzado.
- `manage.py check`, tests y verificaciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.

## 2026-06-29 — Fase 19 — Preparación para despliegue y configuración de producción

### Cambios realizados

- Se fortaleció `config/settings/production.py` para requerir `DJANGO_SECRET_KEY` y `DATABASE_URL` en producción.
- Se hicieron configurables `SITE_ID`, `STATIC_URL`, `MEDIA_URL` y nombre de sitio desde variables de entorno.
- Se ajustaron banderas de seguridad de producción para SSL, cookies seguras, HSTS y proxy SSL desde entorno.
- Se creó `.env.production.example` sin secretos reales.
- Se agregó `/healthz/` como healthcheck JSON mínimo sin consulta a base de datos.
- Se creó `docs/DEPLOYMENT.md` con pasos de despliegue, variables, PostGIS, collectstatic, Site domain, healthcheck, media files y checklist.
- Se agregaron tests básicos para `/healthz/` y continuidad de home, sitemap y robots.
- Se documentó que el `docker-compose.yml` actual es de desarrollo y que producción debe usar variables reales y persistencia para media files.

### Archivos creados

- `.env.production.example`
- `docs/DEPLOYMENT.md`

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `config/settings/base.py`
- `config/settings/production.py`
- `apps/core/views.py`
- `apps/core/urls.py`
- `apps/core/tests.py`

### Migraciones

- No aplica.

### Comandos ejecutados

- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py check --deploy`
- `docker compose exec -e DJANGO_SETTINGS_MODULE=config.settings.production ... web python manage.py check --deploy`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py collectstatic --noinput`

### Pendientes o advertencias

- `check --deploy` puede reportar advertencias esperadas en entorno local si no se ejecuta con dominio HTTPS real y variables productivas completas.
- Con settings de producción, `SECURE_HSTS_PRELOAD=False` puede generar `security.W021`; se deja desactivado hasta confirmar el dominio real.
- `manage.py check`, tests y migraciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.
- No se configuró almacenamiento externo para media files; se evaluará Cloudflare R2, S3 compatible o volumen persistente en una fase posterior.
- No se realizó despliegue real ni configuración de CI/CD.

## 2026-06-29 — Fase 18 — Analítica administrativa básica

### Cambios realizados

- Se implementó el panel interno `/admin-analytics/` dentro de la app `apps.analytics`.
- Se protegió la vista con acceso exclusivo para usuarios staff mediante `staff_member_required`.
- Se agregaron tarjetas de resumen para contenidos activos, solicitudes públicas y clics de contacto.
- Se agregó tabla de métricas por destino activo con conteos de lugares, eventos, rutas, experiencias, clics y solicitudes.
- Se agregó resumen de clics por tipo y ranking de hasta 10 lugares más contactados.
- Se agregaron solicitudes recientes con estado visual, destino, tipo y resumen de contacto.
- Se añadió enlace de navegación visible solo para usuarios staff.
- Se agregaron tests de acceso, permisos y contenido básico del dashboard.

### Archivos creados

- `templates/analytics/dashboard.html`
- `apps/analytics/tests.py`

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `config/urls.py`
- `templates/base.html`
- `apps/analytics/views.py`
- `apps/analytics/urls.py`

### Migraciones

- No aplica.

### Comandos ejecutados

- `python -m py_compile apps\analytics\views.py apps\analytics\urls.py apps\analytics\tests.py config\urls.py`
- `docker compose exec web python manage.py test apps.analytics --noinput`
- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions apps.analytics --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `manage.py check`, tests y migraciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.
- No se implementó tracking de visitas, analytics externo, exportación, filtros avanzados ni gráficos complejos.

## 2026-06-29 — Fase 17 — Sitemap XML y robots.txt

### Cambios realizados

- Se implementó `/sitemap.xml` con el framework de sitemaps de Django.
- Se creó un sitemap dinámico por tipo de contenido público: vistas estáticas, destinos, secciones de destino, lugares, eventos, rutas y experiencias.
- Se filtró el sitemap para incluir solo destinos y contenidos activos asociados a destinos activos.
- Se implementó `/robots.txt` como respuesta `text/plain` con sitemap absoluto y bloqueos para admin, endpoint JSON del mapa y rutas de tracking de contacto.
- Se agregaron tests básicos para validar contenido, tipo de respuesta y exclusiones de sitemap/robots.
- Se mantuvieron fuera del alcance analytics, Search Console, sitemap de imágenes, índice de sitemaps, RSS, reservas, pagos, reviews y login público.

### Archivos creados

- `apps/core/sitemaps.py`

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `config/urls.py`
- `apps/core/urls.py`
- `apps/core/views.py`
- `apps/core/tests.py`

### Migraciones

- No aplica.

### Comandos ejecutados

- `python -m py_compile apps\core\sitemaps.py apps\core\views.py config\urls.py apps\core\urls.py apps\core\tests.py`
- `docker compose exec web python manage.py test apps.core --noinput`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `manage.py check`, tests y migraciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.
- En desarrollo, el sitemap XML usa el dominio configurado por `django.contrib.sites`; en producción se debe ajustar el dominio real del sitio.
- No se implementó sitemap de imágenes, índice de sitemaps, Search Console ni analytics.

## 2026-06-29 — Fase 16 — SEO avanzado, Open Graph y datos estructurados

### Cambios realizados

- Se creó un helper reutilizable en `apps/core/seo.py` para limpiar textos, truncar descripciones, construir URLs absolutas, resolver imágenes sociales y serializar JSON-LD.
- Se centralizó en `templates/base.html` la salida de title, meta description, canonical, Open Graph, Twitter Cards y JSON-LD.
- Se agregó metadata SEO server-rendered para home, destinos, lugares, mapa, eventos, rutas, experiencias y formularios públicos.
- Se implementaron schemas básicos `WebSite`, `CollectionPage`, `TouristDestination`, `LocalBusiness`, `Event`, `Article`, `TouristAttraction` y `WebPage` según tipo de página.
- Se agregó selección conservadora de imágenes sociales por entidad cuando existe imagen pública.
- Se añadieron tests básicos de canonical, Open Graph y JSON-LD parseable para páginas públicas principales.
- No se implementaron sitemap XML, robots.txt, analytics, reservas, pagos, reviews, favoritos ni login público.

### Archivos creados

- `apps/core/seo.py`

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `templates/base.html`
- `apps/core/views.py`
- `apps/destinations/views.py`
- `apps/places/views.py`
- `apps/events/views.py`
- `apps/routes/views.py`
- `apps/experiences/views.py`
- `apps/submissions/views.py`
- `apps/core/tests.py`
- `apps/destinations/tests.py`
- `apps/places/tests.py`
- `apps/events/tests.py`
- `apps/routes/tests.py`
- `apps/experiences/tests.py`
- `apps/submissions/tests.py`

### Migraciones

- No aplica.

### Comandos ejecutados

- `python -m py_compile apps\core\seo.py apps\core\views.py apps\destinations\views.py apps\places\views.py apps\events\views.py apps\routes\views.py apps\experiences\views.py apps\submissions\views.py`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`
- `npm run build:css`
- `node --check static/js/place-map.js`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `npm run build:css` puede seguir mostrando el aviso no bloqueante de Browserslist/caniuse-lite documentado en la Fase 15.
- `manage.py check`, tests y migraciones pueden mostrar los warnings no bloqueantes conocidos de `treebeard.E001`.
- La fase no incluye sitemap XML, robots.txt, Search Console ni analytics externo.

## 2026-06-29 — Fase 15 — Cierre técnico del MVP

### Cambios realizados

- Se revisó el estado del repositorio con `git status --short`; Git ya está inicializado.
- Se revisó la estructura base del proyecto, configuración Docker, variables de entorno de ejemplo, dependencias Python/npm, Tailwind y assets de marca.
- Se validó que `.gitignore` cubre `.env`, `.venv/`, `node_modules/`, caches, SQLite, coverage, `staticfiles/` y uploads en `media/`.
- Se confirmó que `static/brand/LOGO_ITACA.svg` existe y está documentado como logo oficial.
- Se reorganizó `README.md` como documento final del MVP con instalación, variables, comandos, rutas, administración, flujo de solicitudes, testing, advertencias y próximas fases.
- Se creó `docs/CHECKLIST_MVP.md` con checklist funcional de navegación, administración, datos semilla y calidad técnica.
- Se documentaron los warnings conocidos de Wagtail/treebeard como no bloqueantes.
- Se ejecutó `npx update-browserslist-db@latest`; el comando reportó `caniuse-lite` actualizado y sin cambios de targets.
- Se ejecutó la suite principal de pruebas y la verificación de migraciones.

### Archivos creados

- `docs/CHECKLIST_MVP.md`

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No aplica.
- No se crearon migraciones.

### Comandos ejecutados

- `git status --short`
- `npx update-browserslist-db@latest`
- `npm run build:css`
- `node --check static/js/place-map.js`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `npm run build:css` sigue mostrando aviso de Browserslist sobre `caniuse-lite`, aunque `npx update-browserslist-db@latest` reporta la versión instalada como actualizada. No bloquea el build.
- `manage.py check`, tests y verificación de migraciones pasan con dos warnings no bloqueantes conocidos de `treebeard.E001`.
- El worktree contiene cambios previos no relacionados directamente con esta fase y archivos sin seguimiento de fases anteriores; no se revirtieron.
- No se implementaron funcionalidades nuevas, modelos, apps, URLs ni migraciones.

## 2026-06-29 — Fase 14B — Refinamiento visual dirigido

### Cambios realizados

- Se refinó la dirección visual de la interfaz pública para acercarla a un portal turístico editorial colombiano.
- Se ajustó el header con logo proporcionado, marca clara, eslogan discreto, navegación más sobria y CTA secundario.
- Se rediseñó la home con hero más aspiracional, jerarquía de portada, bloque editorial y transiciones de sección más cuidadas.
- Se ajustó la página individual de destino para equilibrar marca Ítaca, hero editorial y acentos locales del destino.
- Se refinó el directorio de lugares, la ficha individual, el mapa, los listados de eventos, rutas y experiencias.
- Se mejoraron tarjetas de destinos, lugares, eventos, rutas y experiencias con proporciones de imagen, badges, espaciado y títulos más consistentes.
- Se creó una capa moderada de componentes CSS reutilizables para contenedores, secciones, badges, botones, tarjetas, filtros, formularios y estados vacíos.
- Se ajustó Tailwind para incluir nombres semánticos oficiales de color y familias tipográficas `heading` y `body`.
- Se reorganizó visualmente el formulario público de registro en cinco secciones: destino/tipo, información del negocio, contacto, ubicación y redes/detalles.
- Se normalizó el uso tipográfico para reservar Playfair Display a encabezados principales y dejar DM Sans en navegación, formularios, metadatos y tarjetas funcionales.
- Se validaron visualmente las rutas públicas solicitadas en navegador de escritorio y móvil, sin overflow horizontal.

### Archivos creados

- No se crearon archivos nuevos en esta fase.

### Archivos modificados

- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`
- `tailwind.config.js`
- `static/src/input.css`
- `static/css/output.css`
- `templates/base.html`
- `templates/core/home.html`
- `templates/destinations/destination_list.html`
- `templates/destinations/destination_detail.html`
- `templates/destinations/partials/destination_card.html`
- `templates/places/place_list.html`
- `templates/places/place_detail.html`
- `templates/places/place_map.html`
- `templates/places/partials/place_card.html`
- `templates/places/partials/place_results.html`
- `templates/events/event_list.html`
- `templates/events/partials/event_card.html`
- `templates/routes/route_list.html`
- `templates/routes/partials/route_card.html`
- `templates/experiences/experience_list.html`
- `templates/experiences/partials/experience_card.html`
- `templates/submissions/business_submission_form.html`
- `templates/submissions/business_submission_success.html`

### Migraciones

- No aplica.
- `makemigrations --check --dry-run` confirmó que no hay cambios de modelos pendientes.

### Comandos ejecutados

- `npm run build:css`
- `node --check static/js/place-map.js`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `npm run build:css` pasa con aviso de `caniuse-lite` desactualizado.
- `manage.py check`, tests y `makemigrations --check --dry-run` pasan, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- No se agregaron modelos, migraciones, nuevas URLs ni funcionalidades de negocio.

## 2026-06-29 — Fase 14 — Consolidación UX, navegación e identidad visual oficial

### Cambios realizados

- Se definió la paleta oficial de Ítaca como variables CSS globales y semánticas.
- Se actualizó Tailwind para alinear los alias de color con azul profundo, terracota, arena cálida, verde natural, oro suave, blanco cálido y grafito.
- Se configuró Playfair Display para títulos y DM Sans para navegación, cuerpo, formularios, botones y componentes funcionales.
- Se integró `static/brand/LOGO_ITACA.svg` en header y footer.
- Se consolidaron estilos reutilizables para botones, tarjetas, badges, breadcrumbs y estados vacíos.
- Se ajustó el header, footer y hero global para una identidad turística colombiana más editorial y cálida.
- Se ajustaron colores del mapa para usar la paleta oficial en marcadores.
- Se agregaron smoke tests para rutas públicas principales del MVP.

### Archivos creados

- No se crearon archivos nuevos en esta fase.

### Archivos modificados

- `static/src/input.css`
- `static/css/output.css`
- `static/js/place-map.js`
- `tailwind.config.js`
- `templates/base.html`
- `templates/core/home.html`
- `apps/core/tests.py`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No aplica.
- `makemigrations --check --dry-run` confirmó que no hay cambios de modelos pendientes.

### Comandos ejecutados

- `npm run build:css`
- `node --check static/js/place-map.js`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `static/brand/LOGO_ITACA.svg` existe y quedó integrado; debe mantenerse como fuente oficial del logo.
- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- `npm run build:css` pasa con aviso de `caniuse-lite` desactualizado.
- No se agregaron modelos, migraciones, reservas, pagos, reviews, favoritos ni login público.

## 2026-06-29 — Fase 13 — Conversión manual de solicitudes a lugares

### Cambios realizados

- Se agregó `converted_place` en `BusinessSubmission` para trazar solicitudes convertidas.
- Se creó el servicio `convert_submission_to_place()` para convertir solicitudes revisadas en lugares.
- Se validan destino, categoría, contacto mínimo y conversión previa antes de crear el `Place`.
- La conversión crea lugares con `is_active=False`, `is_verified=False` e `is_featured=False`.
- Se copia la información principal de la solicitud hacia `Place`.
- Se agrega `services_text` al final de la descripción del lugar sin crear entidades `Service`.
- La solicitud queda en estado `converted`, con `converted_place` asignado y nota administrativa de conversión.
- Se agregó acción de admin para convertir solicitudes seleccionadas en lugares inactivos.
- Se agregaron tests de servicio, duplicados, slug alternativo, estado, copia de campos y acción de admin.

### Archivos creados

- `apps/submissions/services.py`
- `apps/submissions/migrations/0002_businesssubmission_converted_place.py`

### Archivos modificados

- `apps/submissions/models.py`
- `apps/submissions/admin.py`
- `apps/submissions/tests.py`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- Se creó y aplicó `submissions.0002_businesssubmission_converted_place`.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations submissions`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py test apps.submissions`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- La conversión manual no publica el lugar; el administrador debe revisarlo y activarlo después.
- No se implementó publicación automática, conversión a eventos/experiencias/rutas, login público, reservas, pagos, reviews ni favoritos.

## 2026-06-29 — Fase 12 — Solicitudes públicas de registro

### Cambios realizados

- Se creó el modelo `BusinessSubmission` para recibir solicitudes públicas sin publicar contenido automáticamente.
- Se agregó estado de revisión con valores `pending`, `in_review`, `approved`, `rejected` y `converted`.
- Se configuró el admin de Django para revisar solicitudes, consultar auditoría y cambiar estado mediante acciones simples.
- Se creó `BusinessSubmissionForm` exponiendo solo campos públicos y validando al menos un canal de contacto.
- Se implementaron las rutas `/registrar-negocio/`, `/destinos/<destination_slug>/registrar-negocio/` y `/registrar-negocio/gracias/`.
- Se capturan `source_url`, `ip_address` y `user_agent` al recibir una solicitud válida.
- Se agregó formulario global con selección de destino activo y formulario contextual con destino fijado desde la URL.
- Se enlazó el formulario desde la navegación global, la home y la página individual de destino.
- Se agregaron templates públicos de formulario y confirmación.
- Se agregaron tests de modelo, formulario, vistas global/contextual, auditoría y página de éxito.

### Archivos creados

- `apps/submissions/forms.py`
- `apps/submissions/migrations/0001_initial.py`
- `apps/submissions/tests.py`
- `templates/submissions/business_submission_form.html`
- `templates/submissions/business_submission_success.html`

### Archivos modificados

- `apps/submissions/models.py`
- `apps/submissions/admin.py`
- `apps/submissions/views.py`
- `apps/submissions/urls.py`
- `config/urls.py`
- `templates/base.html`
- `templates/core/home.html`
- `templates/destinations/destination_detail.html`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- Se creó y aplicó `submissions.0001_initial`.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations submissions`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py test apps.submissions`
- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences apps.submissions --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `Invoke-WebRequest http://localhost:8000/registrar-negocio/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/registrar-negocio/`
- `Invoke-WebRequest http://localhost:8000/registrar-negocio/gracias/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- `npm run build:css` pasa con aviso de `caniuse-lite` desactualizado.
- Las solicitudes públicas entran en estado `pending` y requieren revisión administrativa.
- No se implementó publicación automática, conversión automática a `Place`, login público, reservas, pagos, reviews ni favoritos.

## 2026-06-29 — Fase 11 — Experiencias por destino

### Cambios realizados

- Se creó el modelo `Experience` asociado obligatoriamente a `Destination`.
- Se agregó relación opcional con `Place`, validando que el lugar pertenezca al mismo destino.
- Se agregó slug único por destino, sincronización de coordenadas con `PointField` y métodos `get_absolute_url()`, `get_whatsapp_url()` y `get_google_maps_url()`.
- Se configuró el admin de Django para gestionar experiencias.
- Se implementaron las rutas `/destinos/<destination_slug>/experiencias/` y `/destinos/<destination_slug>/experiencias/<experience_slug>/`.
- Se creó el listado público de experiencias con filtros GET por texto, tipo y destacadas.
- Se creó la página individual de experiencia con SEO básico, breadcrumb, datos rápidos, información práctica, lugar asociado y contacto directo.
- Se actualizó la página individual de destino para enlazar a experiencias reales y mostrar experiencias destacadas.
- Se agregaron 4 experiencias ficticias al comando `seed_itaca_base`.
- Se agregaron tests de modelo, validación, listado, filtros, detalle, destino y semilla.

### Archivos creados

- `apps/experiences/migrations/0001_initial.py`
- `apps/experiences/tests.py`
- `templates/experiences/experience_list.html`
- `templates/experiences/experience_detail.html`
- `templates/experiences/partials/experience_card.html`

### Archivos modificados

- `apps/experiences/models.py`
- `apps/experiences/admin.py`
- `apps/experiences/views.py`
- `apps/experiences/urls.py`
- `apps/core/management/commands/seed_itaca_base.py`
- `apps/core/tests.py`
- `apps/destinations/views.py`
- `apps/destinations/tests.py`
- `templates/destinations/destination_detail.html`
- `config/urls.py`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- Se creó y aplicó `experiences.0001_initial`.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations experiences`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py seed_itaca_base`
- `docker compose exec web python manage.py test apps.experiences`
- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes apps.experiences --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py seed_itaca_base` (segunda ejecución para validar idempotencia)
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/experiencias/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/experiencias/experiencia-de-cacao-local/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- `npm run build:css` pasa con aviso de `caniuse-lite` desactualizado.
- Las experiencias semilla son ficticias y no representan oferta oficial.
- La segunda ejecución de `seed_itaca_base` actualizó 4 experiencias existentes, sin crear duplicados.
- No se implementaron reservas, pagos, reviews, favoritos, disponibilidad por fechas ni tracking específico de experiencias.

## 2026-06-29 — Fase 10 — Rutas y planes sugeridos por destino

### Cambios realizados

- Se creó el modelo `Route` asociado obligatoriamente a `Destination`.
- Se creó el modelo `RouteStop` para paradas ordenadas, libres o asociadas opcionalmente a lugares.
- Se agregó slug único por destino para rutas y restricción `route + order` para evitar paradas duplicadas en la misma ruta.
- Se configuró el admin de Django para rutas con paradas inline.
- Se implementaron las rutas `/destinos/<destination_slug>/rutas/` y `/destinos/<destination_slug>/rutas/<route_slug>/`.
- Se creó el listado público de rutas con filtros GET por texto, tipo y dificultad.
- Se creó la página individual de ruta con SEO básico, breadcrumb, datos rápidos y paradas ordenadas.
- Se actualizó la página individual de destino para enlazar a rutas reales y mostrar rutas destacadas.
- Se agregaron 3 rutas ficticias y 10 paradas al comando `seed_itaca_base`.
- Se agregaron tests de modelos, listado, filtros, detalle, destino y semilla.

### Archivos creados

- `apps/routes/migrations/0001_initial.py`
- `apps/routes/tests.py`
- `templates/routes/route_list.html`
- `templates/routes/route_detail.html`
- `templates/routes/partials/route_card.html`

### Archivos modificados

- `apps/routes/models.py`
- `apps/routes/admin.py`
- `apps/routes/views.py`
- `apps/routes/urls.py`
- `apps/core/management/commands/seed_itaca_base.py`
- `apps/core/tests.py`
- `apps/destinations/views.py`
- `apps/destinations/tests.py`
- `templates/destinations/destination_detail.html`
- `config/urls.py`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- Se creó y aplicó `routes.0001_initial`.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations routes`
- `npm run build:css`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py seed_itaca_base`
- `docker compose exec web python manage.py seed_itaca_base` (segunda ejecución para validar idempotencia)
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.routes`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events apps.routes --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/rutas/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/rutas/plan-familiar-de-un-dia-en-villanueva/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Las rutas semilla son ficticias y no representan planes oficiales.
- La segunda ejecución de `seed_itaca_base` actualizó 3 rutas y 10 paradas existentes, sin crear duplicados.
- No se implementaron mapas de ruta, cálculo automático, experiencias, reservas, pagos ni reviews.

## 2026-06-29 — Fase 09 — Eventos por destino

### Cambios realizados

- Se creó el modelo `Event` asociado obligatoriamente a `Destination`.
- Se agregó slug único por destino, sincronización de coordenadas con `PointField` y métodos `get_absolute_url()`, `is_upcoming()`, `get_whatsapp_url()` y `get_google_maps_url()`.
- Se configuró el admin de Django para gestionar eventos.
- Se implementaron las rutas `/destinos/<destination_slug>/eventos/` y `/destinos/<destination_slug>/eventos/<event_slug>/`.
- Se creó el listado público de eventos con filtros GET por texto, categoría y próximos.
- Se creó la página individual de evento con SEO básico, breadcrumb, fecha, lugar, descripción, organizador y enlaces directos de contacto.
- Se actualizó la página individual de destino para enlazar a eventos reales y mostrar máximo 3 próximos eventos.
- Se agregaron 4 eventos ficticios de desarrollo al comando `seed_itaca_base`.
- Se agregaron tests de modelo, listado, filtros, detalle, destino y semilla.

### Archivos creados

- `apps/events/migrations/0001_initial.py`
- `apps/events/tests.py`
- `templates/events/event_list.html`
- `templates/events/event_detail.html`
- `templates/events/partials/event_card.html`

### Archivos modificados

- `apps/events/models.py`
- `apps/events/admin.py`
- `apps/events/views.py`
- `apps/events/urls.py`
- `apps/core/management/commands/seed_itaca_base.py`
- `apps/core/tests.py`
- `apps/destinations/views.py`
- `apps/destinations/tests.py`
- `templates/destinations/destination_detail.html`
- `config/urls.py`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- Se creó y aplicó `events.0001_initial`.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py makemigrations events`
- `npm run build:css`
- `docker compose exec web python manage.py migrate`
- `docker compose exec web python manage.py seed_itaca_base`
- `docker compose exec web python manage.py seed_itaca_base` (segunda ejecución para validar idempotencia)
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.events`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places apps.events --noinput`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/eventos/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/eventos/festival-local-de-sabores-llaneros/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Los eventos semilla son ficticios y no representan programación oficial.
- La segunda ejecución de `seed_itaca_base` actualizó 4 eventos existentes y no creó duplicados.
- No se implementaron compra de entradas, reservas, pagos, rutas, experiencias, reviews ni favoritos.

## 2026-06-29 — Fase 08 — Datos semilla georreferenciados y validación visual del mapa

### Cambios realizados

- Se actualizaron los datos semilla de Villanueva, Casanare con coordenadas aproximadas de desarrollo.
- Se agregaron coordenadas aproximadas a los 6 lugares ficticios del comando `seed_itaca_base`.
- Se mantuvo la idempotencia del comando usando `update_or_create` y los slugs existentes.
- Se agregó un comentario en el comando semilla aclarando que las coordenadas no representan ubicaciones reales de establecimientos.
- Se agregaron tests para validar destino georreferenciado, lugares con coordenadas e idempotencia de la semilla.
- Se agregaron tests para validar que el endpoint del mapa devuelve puntos después de ejecutar la semilla.
- Se validó visualmente el mapa en navegador: Leaflet cargó tiles, 6 marcadores y filtros por categoría.

### Archivos creados

- No se crearon archivos nuevos.

### Archivos modificados

- `apps/core/management/commands/seed_itaca_base.py`
- `apps/core/tests.py`
- `apps/places/tests.py`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No se crearon migraciones.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py test apps.core apps.places --noinput`
- `docker compose exec web python manage.py test apps.core apps.places`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py seed_itaca_base`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/mapa/puntos/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/mapa/`
- Validación en navegador de `/destinos/villanueva-casanare/mapa/`: 6 marcadores, tiles de Leaflet, estado vacío oculto y filtro `Cafeterías` con 1 marcador visible.

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Las coordenadas son aproximadas y solo sirven para desarrollo; no representan ubicaciones reales de establecimientos.
- No se implementaron eventos, rutas, experiencias, reservas ni pagos.

## 2026-06-29 — Fase 07 — Mapa público de lugares por destino

### Cambios realizados

- Se creó la ruta `/destinos/<destination_slug>/mapa/` para el mapa público contextualizado por destino.
- Se creó el endpoint JSON `/destinos/<destination_slug>/mapa/puntos/` para lugares activos con coordenadas.
- Se agregó el template del mapa con Leaflet, filtros visuales por categoría, breadcrumb, SEO básico y estado vacío.
- Se agregó JavaScript simple para cargar puntos, crear marcadores, ajustar bounds, filtrar por categoría y mostrar popups.
- Se configuraron los popups con enlaces a detalle, `Cómo llegar` y WhatsApp usando tracking interno.
- Se actualizó la página individual de destino para enlazar el mapa real como sección disponible.
- Se ampliaron tests de `apps.places` para mapa, endpoint JSON, exclusión por destino/estado/coordenadas y enlace desde destino.

### Archivos creados

- `templates/places/place_map.html`
- `static/js/place-map.js`

### Archivos modificados

- `apps/destinations/views.py`
- `apps/places/views.py`
- `apps/places/urls.py`
- `apps/places/tests.py`
- `config/urls.py`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No se crearon migraciones.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.places`
- `npm run build:css`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places --noinput`
- `node --check static/js/place-map.js`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/mapa/`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/mapa/puntos/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- La primera corrida integrada sin `--noinput` chocó con una base `test_itaca` existente tras ejecutar tests en paralelo; se repitió con `--noinput` y pasó correctamente.
- En la Fase 07, el endpoint de Villanueva respondió una lista vacía porque los datos semilla no tenían coordenadas cargadas; esto queda resuelto en la Fase 08.
- El mapa usa Leaflet con tiles públicos de OpenStreetMap para desarrollo; en producción conviene evaluar un proveedor de tiles dedicado si el tráfico crece.
- No se implementaron rutas turísticas, eventos, experiencias, reservas ni pagos.

## 2026-06-29 — Fase 06 — Página individual de lugar y tracking de contacto

### Cambios realizados

- Se creó la ruta pública `/destinos/<destination_slug>/lugares/<place_slug>/` para fichas individuales de lugares.
- Se agregó la ruta interna `/destinos/<destination_slug>/lugares/<place_slug>/contacto/<click_type>/` para tracking y redirección de contacto.
- Se actualizó `Place.get_absolute_url()` para usar la URL real del detalle con namespace de Django.
- Se implementó la página individual de lugar con breadcrumb, SEO básico, hero, descripción, servicios, horarios, precios, ubicación, galería y lugares relacionados.
- Se agregó tracking de clics para WhatsApp, teléfono, mapa, sitio web, Instagram y Facebook mediante `PlaceContactClick`.
- Se actualizaron las tarjetas del directorio para que `Ver lugar`, WhatsApp y `Cómo llegar` usen rutas reales o tracking interno.
- Se ampliaron tests de `apps.places` para detalle, aislamiento por destino, enlaces del directorio y redirecciones de contacto.

### Archivos creados

- `templates/places/place_detail.html`

### Archivos modificados

- `apps/places/models.py`
- `apps/places/views.py`
- `apps/places/urls.py`
- `apps/places/tests.py`
- `templates/places/partials/place_card.html`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No se crearon migraciones.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.places`
- `npm run build:css`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/lugares/sabana-cafe-local/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Las redirecciones de contacto generan métricas en `PlaceContactClick`; no se implementaron reservas, pagos ni paneles de negocio.
- No se implementaron mapa funcional, eventos, rutas, experiencias, reviews ni favoritos.

## 2026-06-29 — Fase 05 — Directorio público de lugares por destino

### Cambios realizados

- Se creó la ruta contextual `/destinos/<destination_slug>/lugares/`.
- Se implementó la vista pública de lugares activos por destino.
- Se agregaron filtros server-rendered por texto, categoría, servicio, destacado y verificado.
- Se agregó soporte de mejora progresiva con HTMX mediante `HX-Request` y partial de resultados.
- Se crearon templates para el directorio, resultados y tarjetas de lugar.
- Se actualizaron los accesos de la página individual de destino para que `Lugares` enlace a la ruta real.
- Se agregó carga de HTMX en el template base.
- Se ampliaron tests de `apps.places` para ruta, 404, filtros, HTMX, aislamiento por destino y enlaces de contacto.

### Archivos creados

- `templates/places/place_list.html`
- `templates/places/partials/place_card.html`
- `templates/places/partials/place_results.html`

### Archivos modificados

- `apps/destinations/views.py`
- `apps/places/views.py`
- `apps/places/urls.py`
- `apps/places/tests.py`
- `config/urls.py`
- `templates/base.html`
- `templates/destinations/destination_detail.html`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No se crearon migraciones.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.places`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `docker compose exec web python manage.py test apps.core apps.destinations apps.places`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/lugares/`
- `Invoke-WebRequest` con header `HX-Request` sobre `/destinos/villanueva-casanare/lugares/?q=cafe`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Los enlaces `Ver lugar` apuntan a `/destinos/<slug>/lugares/<place_slug>/`, pero la página individual de lugar no se implementa todavía.
- No se implementaron mapa funcional, eventos, rutas, experiencias, reservas ni pagos.

## 2026-06-29 — Fase 04 — Página individual de destino e identidad visual local

### Cambios realizados

- Se creó la ruta pública `/destinos/<slug>/` para destinos activos.
- Se agregó `Destination.get_absolute_url()` sin cambios de base de datos.
- Se creó la vista de detalle de destino con `DetailView`.
- Se creó el template de detalle con hero, breadcrumb, SEO básico y variables visuales por destino.
- Se agregaron secciones narrativas condicionadas para descripción, historia, identidad cultural e inspiración visual.
- Se agregaron accesos preparados a futuras secciones: lugares, mapa, eventos, rutas y experiencias.
- Se agregó una vista previa opcional de máximo 3 lugares activos del destino, sin enlaces ni directorio.
- Se actualizó la tarjeta pública de destino para usar la URL real del detalle.
- Se ampliaron tests de destinos para detalle activo, detalle inactivo, narrativa, URL absoluta y enlaces desde listado.

### Archivos creados

- `templates/destinations/destination_detail.html`

### Archivos modificados

- `apps/destinations/models.py`
- `apps/destinations/views.py`
- `apps/destinations/urls.py`
- `apps/destinations/tests.py`
- `templates/destinations/partials/destination_card.html`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No se crearon migraciones.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.destinations`
- `docker compose exec web python manage.py makemigrations --check --dry-run`
- `Invoke-WebRequest http://localhost:8000/destinos/villanueva-casanare/`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Los accesos a lugares, mapa, eventos, rutas y experiencias son enlaces preparados para fases futuras.
- No se implementaron directorio de lugares, mapa funcional, eventos, rutas, experiencias, reservas ni pagos.

## 2026-06-29 — Fase 03 — Home dinámica y listado público de destinos

### Cambios realizados

- Se conectó la home global al modelo `Destination`.
- Se muestran destinos destacados activos en la home, con fallback a destinos activos si no hay destacados.
- Se agregó estado vacío en home cuando no existen destinos activos.
- Se creó la ruta pública `/destinos/`.
- Se creó el listado público de destinos activos.
- Se creó un partial reutilizable para tarjetas públicas de destino.
- Se actualizó la navegación global para enlazar a `/destinos/`.
- Se agregó SEO básico para home y listado de destinos.
- Se agregaron tests de vistas públicas para home y listado de destinos.

### Archivos creados

- `apps/core/tests.py`
- `templates/destinations/destination_list.html`
- `templates/destinations/partials/destination_card.html`

### Archivos modificados

- `apps/core/views.py`
- `apps/destinations/views.py`
- `apps/destinations/urls.py`
- `apps/destinations/tests.py`
- `config/urls.py`
- `templates/base.html`
- `templates/core/home.html`
- `static/css/output.css`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- No se crearon migraciones.
- `makemigrations --check --dry-run` confirmó que no hay cambios pendientes.

### Comandos ejecutados

- `npm run build:css`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test apps.core apps.destinations`
- `docker compose exec web python manage.py makemigrations --check --dry-run`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail mantiene dos warnings no bloqueantes de `treebeard.E001`.
- Los enlaces visuales `Ver destino` apuntan a la URL futura `/destinos/<slug>/`, pero esa vista individual no se implementa todavía.
- No se implementaron lugares públicos, mapas, eventos, rutas, experiencias, reservas ni pagos.

## 2026-06-29 — Fase 02 — Modelos multi-destino

### Cambios realizados

- Se creó el modelo `Destination` como eje territorial de la plataforma.
- Se crearon los modelos `Category`, `Service`, `Place`, `PlaceImage` y `PlaceContactClick`.
- Se agregó `PointField` en destinos y lugares para preparar mapas y búsquedas geográficas.
- Se implementó sincronización automática de `latitude` y `longitude` hacia `location`.
- Se configuró unicidad global para `Destination.slug`, `Category.slug` y `Service.slug`.
- Se configuró unicidad de `Place.slug` por destino mediante `destination + slug`.
- Se configuró el admin de Django para destinos, categorías, servicios, lugares, imágenes inline y clics de contacto de solo lectura.
- Se agregó el comando idempotente `seed_itaca_base`.
- Se agregaron tests básicos para slugs, relaciones multi-destino, URLs de WhatsApp y Google Maps.

### Archivos creados

- `apps/destinations/migrations/0001_initial.py`
- `apps/destinations/tests.py`
- `apps/places/migrations/0001_initial.py`
- `apps/places/tests.py`
- `apps/core/management/__init__.py`
- `apps/core/management/commands/__init__.py`
- `apps/core/management/commands/seed_itaca_base.py`

### Archivos modificados

- `apps/destinations/models.py`
- `apps/destinations/admin.py`
- `apps/places/models.py`
- `apps/places/admin.py`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Migraciones

- `destinations.0001_initial` aplicada correctamente.
- `places.0001_initial` aplicada correctamente.

### Comandos ejecutados

- `docker info --format '{{.ServerVersion}}'`
- `docker compose build web`
- `docker compose run --rm web python manage.py makemigrations destinations places`
- `docker compose run --rm web python manage.py migrate`
- `docker compose run --rm web python manage.py check`
- `docker compose run --rm web python manage.py seed_itaca_base`
- `docker compose run --rm web python manage.py seed_itaca_base`
- `docker compose run --rm web python manage.py test apps.destinations apps.places`
- `docker compose run --rm web python manage.py makemigrations --check --dry-run`
- `docker compose run --rm web python manage.py check`
- `docker compose run --rm web python manage.py seed_itaca_base`

### Pendientes o advertencias

- `manage.py check` pasa, pero Wagtail muestra dos warnings no bloqueantes de `treebeard.E001` sobre compatibilidad futura con Treebeard 6.
- Los lugares semilla son ficticios y solo sirven para desarrollo.
- No se implementaron vistas públicas, mapas, eventos, rutas, experiencias, reservas ni pagos.

## 2026-06-29 — Fase 01 — Inicialización base del proyecto

### Cambios realizados

- Se inicializó el proyecto Django `itaca` con configuración modular por entornos.
- Se configuró Wagtail CMS y el admin de Django para uso futuro.
- Se creó la estructura base de apps sin modelos de negocio.
- Se configuró PostgreSQL/PostGIS mediante `DATABASE_URL`.
- Se agregó Tailwind CSS con una primera home pública server-rendered.
- Se agregó Docker para servicios `web` y `db`.
- Se generó un asset visual para el hero inicial de Ítaca.

### Archivos creados

- `manage.py`
- `apps/`
- `config/`
- `templates/base.html`
- `templates/core/home.html`
- `static/src/input.css`
- `static/css/output.css`
- `static/js/site.js`
- `static/images/hero-llanos-villanueva.png`
- `requirements/base.txt`
- `requirements/local.txt`
- `requirements/production.txt`
- `Dockerfile`
- `docker-compose.yml`
- `.env.example`
- `.gitignore`
- `.dockerignore`
- `package.json`
- `package-lock.json`
- `postcss.config.js`
- `tailwind.config.js`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`
- `docs/DECISIONES_TECNICAS.md`

### Archivos modificados

- `config/settings/base.py`
- `README.md`
- `docs/CHANGELOG_DESARROLLO.md`

### Migraciones

- `python manage.py makemigrations` y `python manage.py migrate` no se pudieron ejecutar en esta máquina.
- Motivo: Docker Desktop no está corriendo y el entorno local de Windows no tiene GDAL disponible para GeoDjango.
- La verificación deberá repetirse con Docker Desktop abierto usando PostgreSQL/PostGIS.

### Comandos ejecutados

- `Get-ChildItem -Force`
- `git status --short`
- `python --version`
- `node --version`
- `npm --version`
- `docker --version`
- `docker compose version`
- `New-Item -ItemType Directory -Force ...`
- `Copy-Item ... static/images/hero-llanos-villanueva.png`
- `npm install`
- `npm run build:css`
- `python -m venv .venv`
- `.\\.venv\\Scripts\\python -m pip install --upgrade pip`
- `.\\.venv\\Scripts\\python -m pip install -r requirements\\local.txt`
- `.\\.venv\\Scripts\\python manage.py check`
- `docker compose --env-file .env.example config --services`
- `docker compose --env-file .env.example up -d db`
- `.\\.venv\\Scripts\\python -m compileall -q apps config manage.py`

### Pendientes o advertencias

- Abrir Docker Desktop y ejecutar `docker compose up --build`.
- Copiar `.env.example` a `.env` antes de levantar el servicio `web` con Docker Compose.
- Ejecutar `python manage.py makemigrations`, `python manage.py migrate` y `python manage.py check` dentro del contenedor `web`.
- El check local falló porque GeoDjango requiere GDAL nativo; el Dockerfile ya instala GDAL/GEOS/PROJ para cubrir ese requisito.
