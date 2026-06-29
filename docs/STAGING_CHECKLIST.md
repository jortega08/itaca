# Checklist de staging — Ítaca

## Antes de desplegar

- [ ] Definir proveedor de staging.
- [ ] Crear base PostgreSQL/PostGIS.
- [ ] Configurar variables de entorno.
- [ ] Confirmar dominio o subdominio temporal.
- [ ] Configurar `DJANGO_ALLOWED_HOSTS`.
- [ ] Configurar `CSRF_TRUSTED_ORIGINS`.
- [ ] Definir estrategia de media files.

## Primer despliegue

- [ ] Ejecutar migraciones.
- [ ] Ejecutar collectstatic.
- [ ] Crear superusuario.
- [ ] Configurar Site domain.
- [ ] Verificar `/healthz/`.
- [ ] Verificar `/`.
- [ ] Verificar `/sitemap.xml`.
- [ ] Verificar `/robots.txt`.
- [ ] Verificar `/admin-analytics/` con usuario staff.

## Contenido

- [ ] Cargar o revisar destino piloto.
- [ ] Evitar publicar datos ficticios si será entorno público.
- [ ] Cargar imágenes reales solo si hay media persistente.
