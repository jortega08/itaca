# Despliegue de Ítaca

Esta guía prepara un despliegue futuro de Ítaca. No asume un proveedor específico y puede adaptarse a Railway, Render, Fly.io, VPS u otra infraestructura compatible con Docker o Python.

## Requisitos

- Python 3.13.
- PostgreSQL con PostGIS.
- Dependencias nativas de GeoDjango: GDAL, GEOS y PROJ.
- Variables de entorno de producción.
- Dominio público configurado en el proveedor.
- Estrategia persistente para media files.

## Variables de entorno

Usar `.env.production.example` como referencia. No guardar secretos reales en el repositorio.

Checklist mínimo:

- `DJANGO_SETTINGS_MODULE=config.settings.production`
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL`
- `DJANGO_SITE_ID`
- `DJANGO_SITE_DOMAIN`
- `DJANGO_SITE_NAME`
- `WAGTAILADMIN_BASE_URL`
- `SECURE_SSL_REDIRECT`
- `SESSION_COOKIE_SECURE`
- `CSRF_COOKIE_SECURE`
- `SECURE_HSTS_SECONDS`
- `SECURE_HSTS_INCLUDE_SUBDOMAINS`
- `SECURE_HSTS_PRELOAD`
- `STATIC_URL`
- `MEDIA_URL`
- `USE_S3_MEDIA`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_STORAGE_BUCKET_NAME`
- `AWS_S3_REGION_NAME`
- `AWS_S3_ENDPOINT_URL`
- `AWS_S3_CUSTOM_DOMAIN`
- `AWS_QUERYSTRING_AUTH`
- `AWS_DEFAULT_ACL`
- `AWS_S3_FILE_OVERWRITE`
- `GOOGLE_PLACES_API_KEY`
- `GOOGLE_PLACES_ENABLED`

## Variables mínimas para staging

Un entorno de staging puede iniciar con estas variables, usando valores reales del proveedor y sin guardar secretos en el repositorio:

```env
DJANGO_SETTINGS_MODULE=config.settings.production
DJANGO_SECRET_KEY=
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=
CSRF_TRUSTED_ORIGINS=
DATABASE_URL=
DJANGO_SITE_ID=1
DJANGO_SITE_DOMAIN=
DJANGO_SITE_NAME=Ítaca
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
USE_S3_MEDIA=False
GOOGLE_PLACES_API_KEY=
GOOGLE_PLACES_ENABLED=False
```

Para staging sin media persistente puede usarse `USE_S3_MEDIA=False`. Si se subirán imágenes reales desde admin o Wagtail, activar S3/R2 antes de cargar contenido.

## Google Places API

La integracion con Google Places queda preparada pero apagada por defecto.

- `GOOGLE_PLACES_ENABLED=False` evita consumo accidental de API.
- `GOOGLE_PLACES_API_KEY` debe configurarse solo en el proveedor de despliegue, nunca en archivos versionados.
- La sincronizacion futura debe usar endpoints oficiales de Google Places API y solicitar solo los campos necesarios para controlar costos y cumplir politicas del proveedor.
- No se permite scraping ni copia masiva de resenas externas.

Antes de activar una fase de sincronizacion real, auditar la preparacion con:

```bash
python manage.py audit_google_places_readiness
```

## Base de datos PostgreSQL/PostGIS

Ítaca usa GeoDjango, por lo que la base de datos debe tener PostGIS disponible. La variable `DATABASE_URL` debe usar un esquema compatible con PostGIS:

```bash
postgis://USER:PASSWORD@HOST:5432/DBNAME
```

## Comandos previos

Antes de publicar una instancia:

```bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

## Comandos de runtime por proveedor

El `Dockerfile` usa el script portable de arranque:

```bash
sh scripts/start.sh
```

Ese script ejecuta:

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000}
```

No ejecuta datos semilla ni crea superusuarios automáticamente.

Algunos proveedores separan release command y start command. En ese caso se puede usar:

```bash
python manage.py migrate --noinput && python manage.py collectstatic --noinput
```

Y como start separado:

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

No todos los proveedores manejan estos comandos igual; ajustar según la plataforma elegida sin agregar secrets al repositorio.

## Migraciones

Ejecutar migraciones en producción después de configurar la base de datos:

```bash
python manage.py migrate
```

Verificar que no existan migraciones pendientes antes de desplegar:

```bash
python manage.py makemigrations --check --dry-run
```

## Datos semilla

El comando de semilla crea datos ficticios de desarrollo:

```bash
python manage.py seed_itaca_base
```

No debe ejecutarse en producción real salvo que se trate de demo, staging o una instancia temporal de validación.

## Archivos estáticos

Producción usa WhiteNoise para servir archivos estáticos compilados por Django.

Ejecutar:

```bash
python manage.py collectstatic --noinput
```

Si se modifican clases Tailwind o templates con clases nuevas, compilar CSS antes:

```bash
npm run build:css
```

## Crear superusuario

Crear el primer usuario administrativo:

```bash
python manage.py createsuperuser
```

El admin editorial de Wagtail usa `/admin/` y el admin técnico de Django usa `/django-admin/`.

## Configurar dominio del Site

El sitemap usa `django.contrib.sites`. En producción se debe ajustar el dominio y nombre del sitio desde:

```txt
/django-admin/sites/site/
```

Configurar:

- Domain name: dominio público real, por ejemplo `itaca.example.com`.
- Display name: `Ítaca`.

También definir:

```env
DJANGO_SITE_ID=1
DJANGO_SITE_DOMAIN=itaca.example.com
DJANGO_SITE_NAME=Ítaca
```

## Healthcheck

La aplicación expone:

```txt
/healthz/
```

Respuesta esperada:

```json
{"status": "ok"}
```

El endpoint no consulta base de datos ni expone información sensible. Puede usarse como healthcheck HTTP en el proveedor.

## Almacenamiento persistente de media

En desarrollo, Ítaca usa almacenamiento local para archivos subidos en `media/`.

En producción, se recomienda activar almacenamiento externo compatible con S3 mediante:

- Cloudflare R2.
- AWS S3.
- MinIO.
- Otro proveedor compatible con S3.

### Variables principales

- `USE_S3_MEDIA=True`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_STORAGE_BUCKET_NAME`
- `AWS_S3_REGION_NAME`
- `AWS_S3_ENDPOINT_URL`
- `AWS_S3_CUSTOM_DOMAIN`
- `AWS_QUERYSTRING_AUTH`
- `AWS_DEFAULT_ACL`
- `AWS_S3_FILE_OVERWRITE`

`USE_S3_MEDIA=False` mantiene el filesystem local y no exige credenciales S3/R2.

### Cloudflare R2

Para Cloudflare R2, usar el endpoint S3 compatible del bucket en `AWS_S3_ENDPOINT_URL`.

Ejemplo de placeholder:

```env
USE_S3_MEDIA=True
AWS_ACCESS_KEY_ID=change-me
AWS_SECRET_ACCESS_KEY=change-me
AWS_STORAGE_BUCKET_NAME=itaca-media
AWS_S3_REGION_NAME=auto
AWS_S3_ENDPOINT_URL=https://account-id.r2.cloudflarestorage.com
AWS_S3_CUSTOM_DOMAIN=media.itaca.example.com
AWS_QUERYSTRING_AUTH=False
AWS_DEFAULT_ACL=None
AWS_S3_FILE_OVERWRITE=False
```

No subir credenciales reales al repositorio. Si se usa `AWS_S3_CUSTOM_DOMAIN`, debe apuntar al dominio público configurado para media.

### Advertencia

Si `USE_S3_MEDIA=False`, las imágenes se guardarán en el filesystem local del contenedor o servidor. En proveedores con filesystem efímero, los archivos pueden perderse al reiniciar o redeployar.

## Docker

El `Dockerfile` usa Python 3.13, instala dependencias nativas para GeoDjango y ejecuta `scripts/start.sh` como comando por defecto. Ese script corre migraciones, collectstatic y Gunicorn.

Para una imagen de producción, construir usando requirements de producción:

```bash
docker build --build-arg REQUIREMENTS_FILE=production.txt -t itaca:production .
```

El `docker-compose.yml` actual está orientado a desarrollo local: usa volumen del código, `.env` y sobrescribe el comando con `runserver`, por lo que el cambio del `CMD` productivo no altera el flujo local.

## Advertencias conocidas

- `manage.py check` puede reportar warnings no bloqueantes `treebeard.E001` asociados a Wagtail/treebeard.
- `check --deploy` puede advertir sobre HSTS, SSL, cookies seguras o dominio si las variables de producción no están activas en el entorno local.
- `SECURE_HSTS_PRELOAD` queda en `False` por defecto; activar preload solo cuando el dominio real esté listo para cumplir esa política.
- `npm run build:css` puede mostrar aviso de Browserslist/caniuse-lite sin bloquear la compilación.
- El almacenamiento externo de media files es opcional y depende de variables S3/R2 reales.
- No se configuró despliegue real ni deploy automático.

## Checklist de producción

- [ ] Variables de entorno configuradas.
- [ ] `DJANGO_DEBUG=False`.
- [ ] `DJANGO_ALLOWED_HOSTS` contiene el dominio real.
- [ ] `CSRF_TRUSTED_ORIGINS` contiene orígenes HTTPS reales.
- [ ] Base PostgreSQL/PostGIS disponible.
- [ ] `python manage.py check --deploy` revisado.
- [ ] Migraciones ejecutadas.
- [ ] `collectstatic` ejecutado.
- [ ] Superusuario creado.
- [ ] Dominio de `django.contrib.sites` actualizado.
- [ ] `WAGTAILADMIN_BASE_URL` actualizado.
- [ ] `/healthz/` responde 200.
- [ ] `/sitemap.xml` usa el dominio público correcto.
- [ ] Estrategia persistente para media files definida.
- [ ] `scripts/start.sh` validado como start command o comandos release/start separados.
- [ ] Checklist de staging revisado en `docs/STAGING_CHECKLIST.md`.
- [ ] Backups de base de datos planificados.
