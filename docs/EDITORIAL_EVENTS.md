# Operación editorial de eventos

Esta guía describe cómo investigar, cargar, corregir y auditar eventos reales sin editar decenas de registros a mano ni perder trazabilidad.

## Principios

- Si Ítaca no conoce una hora, no muestra una hora.
- Si no conoce un precio, no muestra un precio.
- Si no conoce una ruta, no inventa una ruta.
- Si la programación es parcial, lo dice.
- Ningún evento real se publica sin una fuente visible y una fecha de revisión.
- No se descargan imágenes de terceros sin licencia o autorización comprobada.

## Cómo investigar

1. Confirma identidad, municipio, edición y rango de fechas.
2. Busca primero una fuente primaria que dependa directamente del evento.
3. Registra fuentes complementarias para horarios, artistas, entradas, movilidad, seguridad o información práctica.
4. Distingue la fecha de publicación (`published_at`) de la fecha en que el equipo revisó la página (`checked_at`). `Event.last_verified_at` representa la última revisión global del evento.
5. Resume el contenido; no copies párrafos extensos ni descargues imágenes.

## Jerarquía recomendada de fuentes

1. Organizador oficial.
2. Alcaldía, Gobernación o instituto público.
3. Cuenta oficial identificada.
4. Medio local o regional confiable.
5. Portal turístico.
6. Otras fuentes.

Una fuente secundaria puede complementar a una primaria. `is_official=true` se reserva para organizadores, entidades responsables, organismos públicos o cuentas oficiales identificables. Un medio o portal turístico puede ser válido sin ser oficial.

## Archivo JSON editorial

Los lotes viven en `data/editorial/events/`. Incluyen solo datos editoriales: destinos por slug, eventos por slug, fuentes por URL y agenda por fecha. No incluyen IDs ni timestamps internos de Django.

Campos esenciales por evento:

- destino con `name`, `slug`, `department` y `region` cuando todavía no existe;
- evento con `slug`, `title`, `start_date`, estado de verificación y estado de programación;
- una o más `sources`;
- `days` con actividades solo cuando existe evidencia suficiente.

Opcionalmente, `images.cover` identifica la pieza vertical o póster que aparecerá en las cards y `images.hero` la fotografía horizontal de la landing. Las rutas son relativas al archivo JSON, deben permanecer dentro del proyecto y solo aceptan JPG, PNG o WebP. Guarda únicamente material propio, autorizado o con licencia compatible en `data/editorial/assets/`.

Una actividad puede incluir opcionalmente `slug`, `has_detail_page`, `start_point`, `end_point`, `route_summary`, `route_notes` y `route_distance_km`. Usa estos campos para desfiles y cabalgatas cuando el material fuente publica el recorrido. El slug debe ser estable y permite actualizar título u horario sin crear duplicados.

La geometría es opcional y usa GeoJSON estándar: `route_geometry` acepta únicamente `LineString`; `start_location`, `end_location` y cada elemento de `points` aceptan únicamente `Point`. Las coordenadas se expresan como `[longitud, latitud]` en SRID 4326. El importador rechaza tipos, estructuras, valores no numéricos y coordenadas fuera de rango. Nunca conviertas automáticamente nombres de calles, afiches o recorridos dibujados en coordenadas. Consulta `docs/EVENT_ROUTES.md` antes de publicar un mapa.

`program_status` puede ser:

- `unknown`: no hay programación confirmada;
- `partial`: existe una parte confirmada y la landing avisa que está en actualización;
- `complete`: el archivo reproduce la agenda completa disponible en la fuente.

## Verificación

- `verified`: hay una fuente oficial que confirma los datos principales o un administrador lo confirma expresamente.
- `needs_review`: solo hay fuentes secundarias fiables, la información es parcial o existen diferencias.
- `pending`: la revisión todavía no termina.

El importador nunca convierte un evento a `verified` por detectar una fuente oficial. La decisión debe quedar explícita en el JSON o en el administrador.

## Dry run e importación

Primero valida sin escribir:

```bash
python manage.py import_editorial_events data/editorial/events/2026-08-colombia-fiestas.json --dry-run
```

Si el resumen y las validaciones son correctos:

```bash
python manage.py import_editorial_events data/editorial/events/2026-08-colombia-fiestas.json
```

La reimportación es idempotente. Los campos presentes se actualizan y los campos omitidos se conservan. No se eliminan actividades existentes salvo que el evento incluya `"replace_program": true`. Las imágenes locales usan un nombre derivado de su hash: una segunda importación reutiliza el mismo archivo y cambiar el asset genera una versión nueva sin sobrescribir silenciosamente la anterior.

Cuando una actividad incluye `points`, la lista se sincroniza de forma idempotente y representa el estado editorial completo de sus puntos públicos: los omitidos en una reimportación se eliminan. Si `points` no aparece, los puntos administrados manualmente se conservan.

Las actividades se identifican inicialmente por día, hora, título y escenario. Para corregir una hora, el importador también acepta una coincidencia única por día, título y escenario y actualiza el registro existente. Si hay ambigüedad, usa `replace_program: true` después de revisar toda la agenda.

Cuando existe `slug` de actividad, el importador lo prioriza dentro del día. Es la opción recomendada para agendas extensas y cambios de última hora.

## Guías vivas y agenda del día

La landing calcula el día seleccionado y los estados temporales al abrirse. No agregues `ahora`, `después` o `finalizada` al JSON: son estados derivados. Para bloques nocturnos que cruzan medianoche, registra la hora final real, por ejemplo `21:00` a `05:00`; la vista entiende que termina al día siguiente.

La agenda completa de Colonias demuestra el patrón recomendado: un bloque por actividad o franja oficial, listas breves de artistas en `description`, rutas textuales solo cuando fueron suministradas y `is_featured` reservado para hitos que necesitan protagonismo visual.

## Corregir o actualizar un dato

1. Revisa la fuente nueva y actualiza su `checked_at`.
2. Modifica solo los campos confirmados en el JSON.
3. Mantén `partial` mientras falten actividades conocidas.
4. Ejecuta dry-run y revisa creaciones, actualizaciones, eliminaciones y errores.
5. Importa y abre la HOME y la superlanding afectada.
6. Ejecuta la auditoría.

## Auditoría

```bash
python manage.py audit_event_content
```

El comando no modifica datos. Reporta eventos activos e importados, ausencia de fuentes y fuentes oficiales, estados `needs_review`, programaciones parciales o desconocidas, próximos eventos sin agenda y fuentes antiguas. Para eventos a menos de 30 días, advierte si `last_verified_at` supera 7 días o está ausente.

## Checklist antes de publicar

- Las fechas coinciden con la fuente.
- Cada horario tiene respaldo directo.
- La fuente oficial se distingue de la informativa.
- `published_at`, `checked_at` y `last_verified_at` no se confunden.
- La agenda parcial está marcada como tal.
- No hay negocios, rutas, precios, horarios o imágenes inventados.
- HOME y superlanding funcionan en desktop y móvil.
