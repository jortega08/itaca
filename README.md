# Ítaca

El viaje empieza aquí.

## Descripción

Ítaca es una plataforma turística colombiana multi-destino para descubrir destinos, experiencias, alojamientos, restaurantes, eventos y planes locales.

Villanueva, Casanare será el primer destino piloto, pero la arquitectura está diseñada para crecer a múltiples ciudades y municipios de Colombia.

## Stack

- Django
- Wagtail CMS
- PostgreSQL/PostGIS
- Django Templates
- HTMX preparado para fases futuras
- Tailwind CSS
- Leaflet
- Docker

## Instalación local con Docker

1. Copia las variables de entorno de ejemplo:

   ```bash
   cp .env.example .env
   ```

2. Levanta los servicios:

   ```bash
   docker compose up --build
   ```

3. En otra terminal, ejecuta migraciones:

   ```bash
   docker compose exec web python manage.py migrate
   ```

4. Crea un superusuario:

   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

5. Visita la aplicación:

   - Home pública: http://localhost:8000/
   - Admin Wagtail: http://localhost:8000/admin/
   - Admin Django: http://localhost:8000/django-admin/

> Nota: el proyecto usa GeoDjango/PostGIS. En desarrollo se recomienda Docker porque la imagen instala GDAL/GEOS/PROJ. Si se ejecuta directamente en Windows, esas librerías nativas deben estar instaladas y visibles para Python.

## Comandos básicos

```bash
docker compose up --build
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
npm install
npm run dev:css
npm run build:css
python manage.py runserver
```

## Datos base

Para cargar datos iniciales de desarrollo:

```bash
python manage.py seed_itaca_base
```

Con Docker:

```bash
docker compose exec web python manage.py seed_itaca_base
```

El comando crea:

- Destino piloto Villanueva, Casanare.
- Categorías base.
- Servicios base.
- Lugares ficticios de desarrollo.

El comando `seed_itaca_base` crea datos ficticios de desarrollo para Villanueva, Casanare, incluyendo coordenadas aproximadas para probar el mapa localmente.

Estas coordenadas no representan ubicaciones reales de establecimientos.

## Rutas públicas actuales

- `/` — Home global de Ítaca.
- `/destinos/` — Listado público de destinos activos.
- `/destinos/<slug>/` — Página individual de destino con identidad visual y narrativa local.
- `/destinos/<slug>/lugares/` — Directorio público de lugares activos por destino.
- `/destinos/<slug>/lugares/<place_slug>/` — Página individual de lugar.
- `/destinos/<slug>/lugares/<place_slug>/contacto/<click_type>/` — Redirección con tracking de contacto.
- `/destinos/<slug>/mapa/` — Mapa público de lugares por destino.
- `/destinos/<slug>/mapa/puntos/` — Endpoint JSON interno para puntos del mapa.

Tipos válidos de contacto:

- `whatsapp`
- `phone`
- `map`
- `website`
- `instagram`
- `facebook`

Rutas futuras preparadas por destino:

- `/destinos/<slug>/eventos/`
- `/destinos/<slug>/rutas/`
- `/destinos/<slug>/experiencias/`

El mapa usa Leaflet y OpenStreetMap en la etapa inicial. En producción se podrá evaluar un proveedor de tiles más robusto si el tráfico aumenta.

## Estructura del proyecto

- `apps/`: aplicaciones Django del dominio turístico.
- `apps/core/`: home global y páginas generales.
- `apps/destinations/`: destinos, identidad visual y narrativa local en fases futuras.
- `apps/places/`: restaurantes, hoteles, alojamientos, piscinas, sitios turísticos y categorías asociadas.
- `apps/events/`: eventos asociados a destinos.
- `apps/routes/`: rutas turísticas o planes sugeridos.
- `apps/experiences/`: experiencias locales y actividades.
- `apps/analytics/`: métricas propias de interacción.
- `apps/submissions/`: formularios públicos para registros y sugerencias.
- `config/settings/`: configuración separada por entorno.
- `templates/`: templates Django server-rendered.
- `static/`: entrada y salida de Tailwind, JavaScript y assets.
- `docs/`: decisiones técnicas y changelog de desarrollo.

## Estado actual

Fase 08: Datos semilla georreferenciados y validación visual del mapa.
