# Integracion futura con Google Places API

## Objetivo

Preparar a Itaca para asociar cada `Place` interno con un perfil oficial de Google Maps mediante `google_place_id`, sin consumir todavia APIs reales ni usar claves productivas.

## Que se prepara en esta fase

- Campos opcionales en `Place` para `google_place_id`, URL publica, rating agregado, conteo de resenas, fecha de sincronizacion y bandera de sincronizacion futura.
- Variables de entorno apagadas por defecto: `GOOGLE_PLACES_API_KEY` y `GOOGLE_PLACES_ENABLED`.
- Helper base en `apps/places/google_places.py` para validar configuracion, construir URLs publicas y decidir si un lugar puede sincronizarse en una fase posterior.
- Accion de Django Admin para crear o actualizar una fuente externa Google en `PlaceExternalReviewSource` desde datos manuales del lugar.
- Comando `audit_google_places_readiness` para auditar preparacion sin hacer llamadas externas.

## Variables de entorno

```env
GOOGLE_PLACES_API_KEY=
GOOGLE_PLACES_ENABLED=False
```

`GOOGLE_PLACES_ENABLED` debe permanecer en `False` hasta implementar una fase de sincronizacion oficial con controles de costo, campos solicitados y manejo de errores.

## Place ID

`google_place_id` guarda el identificador oficial del lugar en Google Maps Platform. Google documenta que los Place IDs pueden cambiar y recomienda refrescarlos si tienen mas de 12 meses.

Referencia oficial: [Place IDs](https://developers.google.com/maps/documentation/places/web-service/place-id).

## Datos permitidos

En esta fase solo se guardan datos manuales, enlaces publicos y metricas agregadas permitidas:

- URL publica de Google Maps.
- Rating agregado.
- Conteo de resenas.
- Fecha de ultima sincronizacion futura.
- Identificador externo para trazabilidad.

Los ratings de Google no son ratings propios de Itaca. Si se muestran en la landing, deben mantenerse como fuente externa mediante `PlaceExternalReviewSource`.

## Que NO se hace

- No scraping.
- No copia masiva de resenas.
- No importacion de comentarios completos.
- No sincronizacion automatica todavia.
- No llamadas reales obligatorias a Google Places API.
- No exposicion de API key en repositorio, templates, respuestas publicas ni JavaScript.
- No tareas programadas ni Celery.

## Flujo futuro recomendado

1. Asociar el lugar con un Google Place ID.
2. Cargar o validar `google_maps_url`.
3. Activar `google_sync_enabled` solo para lugares autorizados.
4. Verificar entorno con `GOOGLE_PLACES_ENABLED=True` y `GOOGLE_PLACES_API_KEY`.
5. Usar endpoints oficiales como Text Search o Place Details para obtener datos permitidos.
6. Solicitar solo los campos necesarios para controlar costos y cumplir politicas.
7. Actualizar `PlaceExternalReviewSource` con `platform=google`, `profile_url`, `external_place_id`, `rating`, `review_count` y `last_synced_at`.
8. Registrar errores operativos sin bloquear la landing publica.

## APIs oficiales relevantes

La documentacion oficial de Google describe Places API como un servicio HTTP para consultar datos e imagenes de lugares. Para una fase futura, los componentes relevantes son:

- [Places API overview](https://developers.google.com/maps/documentation/places/web-service/overview).
- [Text Search (New)](https://developers.google.com/maps/documentation/places/web-service/text-search).
- [Place Details (New)](https://developers.google.com/maps/documentation/places/web-service/place-details).

La futura integracion debe usar APIs oficiales, evitar scraping y respetar politicas, limites y costos del proveedor.
