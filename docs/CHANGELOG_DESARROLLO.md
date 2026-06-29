# Changelog de desarrollo — Ítaca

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
