# Micro-landings y recorridos de actividades

## Cuándo crear una micro-landing

Activa `has_detail_page` cuando una actividad necesita contexto propio: descripción, salida, llegada, recorrido, distancia o recomendaciones. Es apropiado para desfiles, cabalgatas, procesiones, carreras, caminatas, comparsas y rutas internas. No se activa para cada presentación breve de la agenda.

La página solo es pública si el destino, el evento, el día y la actividad están activos, el slug existe y `has_detail_page=true`.

`get_absolute_url()` devuelve la micro-landing cuando la actividad es navegable. En actividades sin landing devuelve la URL del evento padre como fallback seguro; la interfaz solo lo usa como CTA de actividad cuando `has_detail_page` está activo.

## Texto y geometría son datos distintos

- `start_point` y `end_point`: nombres editoriales legibles.
- `route_summary`: descripción textual confirmada del trayecto.
- `route_notes`: recomendaciones o contexto específico del recorrido.
- `route_distance_km`: distancia confirmada por una fuente; no se calcula.
- `route_geometry`: `LineString` real en WGS84/SRID 4326.
- `start_location` y `end_location`: puntos GIS opcionales en WGS84/SRID 4326.

Un recorrido textual puede publicarse sin geometría. En ese caso la micro-landing muestra un fallback intencional y no inicializa Leaflet.

## Cargar GeoJSON

El JSON editorial admite GeoJSON estándar:

```json
{
  "has_detail_page": true,
  "route_geometry": {
    "type": "LineString",
    "coordinates": [
      [-72.1, 4.1],
      [-72.2, 4.2]
    ]
  },
  "start_location": {
    "type": "Point",
    "coordinates": [-72.1, 4.1]
  }
}
```

Este ejemplo es ficticio y sirve solo para explicar el formato. Las coordenadas siempre siguen el orden `[longitud, latitud]`. El importador valida tipo, cantidad de coordenadas, valores numéricos finitos y rangos WGS84; un error detiene todo el lote.

## Cargar puntos de interés

`points` es una lista opcional con `name`, `point_type`, `description`, `location`, `order` e `is_active`. Los tipos disponibles son salida, llegada, hidratación/bebedero, salud, seguridad, parqueadero, baños, tarima, gastronomía, encuentro, información y otro.

```json
{
  "points": [
    {
      "name": "Punto de salud",
      "point_type": "health",
      "description": "Atención básica durante el recorrido.",
      "location": {
        "type": "Point",
        "coordinates": [-72.15, 4.15]
      },
      "order": 10,
      "is_active": true
    }
  ]
}
```

Una lista `points` presente se sincroniza como estado completo e idempotente. Si el campo se omite, se conservan puntos cargados manualmente en Django Admin.

## Validación y publicación

1. Obtén la geometría de una fuente oficial o de un archivo GIS confirmado.
2. Comprueba visualmente el orden longitud/latitud, el inicio, el final y la continuidad.
3. Conserva `route_summary` aunque exista mapa.
4. Ejecuta el importador con `--dry-run`.
5. Importa, abre la micro-landing y prueba el endpoint `recorrido.geojson`.
6. Revisa desktop, móvil, popups, bounds, fallback y texto accesible.

## No inventar coordenadas

No geocodifiques automáticamente una secuencia de calles ni dibujes una línea aproximada desde un póster. Si la fuente solo proporciona texto, publica exclusivamente `route_summary`. Los bebederos u otros puntos sin ubicación exacta pueden mencionarse en `route_notes`, pero no se crean como `EventProgramPoint`.

## Actualizar una ruta

Corrige el GeoJSON en el archivo editorial o en Django Admin, conserva la fuente y vuelve a ejecutar dry-run e importación. El endpoint público se actualiza desde los campos GIS; no hay caché de rutas ni cálculo automático. Nunca reutilices coordenadas de otra actividad por similitud visual o textual.
