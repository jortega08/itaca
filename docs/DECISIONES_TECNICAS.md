# Decisiones técnicas — Ítaca

## Plataforma multi-destino desde el inicio

Ítaca se diseña como plataforma colombiana multi-destino. Villanueva, Casanare será el primer piloto, pero la arquitectura no depende de una única ciudad. Las apps y URLs futuras deben relacionar el contenido turístico con un destino para permitir crecimiento por municipios y ciudades.

## Uso de Django

Django ofrece una base estable para construir una plataforma pública con modelos relacionales, templates server-rendered, administración, seguridad integrada y una estructura clara para dividir responsabilidades por apps.

## Uso de Wagtail

Wagtail se incluye como CMS editorial para permitir que los destinos tengan narrativa, contenido visual, páginas administrables e identidad local sin convertir el producto en una SPA ni depender de un panel externo.

## Uso de PostgreSQL/PostGIS

PostgreSQL es la base de datos principal por su solidez en aplicaciones relacionales. PostGIS se adopta desde el inicio porque Ítaca necesitará mapas, ubicaciones, rutas y búsquedas territoriales asociadas a destinos.

## Modelo Destination como eje territorial

Todo contenido turístico se relaciona con un destino para evitar que Ítaca quede acoplado a una ciudad específica. Esta decisión permite que lugares, métricas y futuras experiencias crezcan por municipio o ciudad sin duplicar arquitectura.

## Home global desacoplada de un único destino

La home de Ítaca consulta destinos activos desde el modelo `Destination`, evitando contenido fijo asociado exclusivamente a Villanueva. Esto permite que el portal crezca hacia múltiples municipios y ciudades de Colombia.

## Listado público de destinos como primera capa de navegación

La ruta `/destinos/` funciona como puerta de entrada a la estructura multi-destino. Desde allí se podrán enlazar páginas individuales de destino, directorios de lugares, eventos, mapas y rutas.

## Página individual de destino como unidad de experiencia local

Cada destino tiene una página propia para presentar narrativa, historia, cultura, colores, imágenes y accesos a futuras secciones. Esto refuerza la visión de Ítaca como plataforma multi-destino, no como directorio genérico.

## Identidad visual dinámica desde datos

Los colores e imágenes del destino se leen desde el modelo `Destination` y se aplican mediante variables CSS o estilos controlados. Esto permite personalizar cada municipio sin duplicar templates.

## Enlaces futuros preparados sin implementar módulos prematuramente

La página de destino prepara accesos a lugares, mapa, eventos, rutas y experiencias, pero esas funcionalidades se desarrollarán en fases independientes para mantener control del alcance.

## Directorio de lugares siempre contextualizado por destino

Los lugares se consultan desde la ruta `/destinos/<slug>/lugares/`, evitando listados globales descontextualizados. Esto mantiene la arquitectura multi-destino y mejora la navegación turística.

## Filtros server-rendered con mejora progresiva

Los filtros del directorio funcionan con GET tradicional y se mejoran con HTMX para actualizar resultados sin recargar toda la página. Esto conserva accesibilidad, SEO y simplicidad.

## Página individual de lugar dentro del contexto de destino

Cada lugar se consulta mediante una URL que incluye el destino, evitando ambigüedad entre lugares con slugs similares en diferentes municipios. La ficha pública mantiene el contexto territorial desde el breadcrumb, la URL y la identidad visual del destino.

## Landing comercial controlada para lugares

La página individual de lugar evoluciona de ficha informativa a landing comercial compartible. Esto aumenta el valor para negocios locales sin convertir Ítaca en un constructor libre de páginas.

## Landing comercial como diferencial de producto

La ficha de lugar evoluciona hacia una landing comercial compartible. Esto permite que los negocios usen su URL de Ítaca como perfil centralizado sin que Ítaca pierda control editorial.

## Personalización sin romper marca Ítaca

Cada lugar puede aportar logo, titulares, colores y mensajes destacados, pero la estructura visual principal sigue controlada por Ítaca para mantener coherencia, confianza y calidad editorial.

## Reputación centralizada sin scraping

Ítaca centraliza reputación externa mediante fuentes registradas en `PlaceExternalReviewSource`. La plataforma prioriza enlaces oficiales, métricas agregadas y resúmenes permitidos, evitando scraping no autorizado o copia masiva de reseñas.

## Kit de promoción público sin login

El kit de promoción de cada lugar es una herramienta pública basada en información ya visible en la landing. No requiere login porque no permite editar datos ni ver información privada.

## QR generado bajo demanda

El QR de la landing se genera dinámicamente desde la URL pública del lugar, sin guardar archivos en media. Esto evita almacenamiento innecesario y mantiene el QR siempre actualizado.

## Promoción sin tracking de visitas

En esta fase no se implementa tracking de visitas ni analítica externa. La medición sigue basada en clics de contacto existentes.

## Analítica de landings sin cookies

Ítaca mide eventos básicos de landings comerciales sin cookies, sin identificación de usuarios y sin fingerprinting. La medición se limita a eventos operativos como vistas de landing, QR, kit promocional y acciones de compartir.

## Separación entre promoción y contacto

Los eventos promocionales se registran en `PlaceLandingEvent`, mientras que los clics de contacto continúan en `PlaceContactClick`. Esta separación permite distinguir visibilidad de intención de contacto.

## Preparacion para Google Places sin consumo automatico

Itaca prepara campos, configuracion y administracion para una integracion futura con Google Places API, pero no consume la API automaticamente en esta fase. Esto evita costos, uso accidental de credenciales y dependencia prematura.

## Google como fuente externa controlada

Los datos de Google se modelan como fuente externa dentro de la reputacion centralizada, manteniendo trazabilidad hacia el perfil original y evitando presentar ratings externos como ratings propios de Itaca.

## Sin scraping de Google Maps

La integracion futura debe usar APIs oficiales y respetar condiciones del proveedor. No se implementa scraping ni copia masiva de resenas.

## Sin edición pública por negocios en esta fase

La personalización de la landing se gestiona desde Django Admin. No se implementa login ni panel de autogestión para negocios para evitar complejidad prematura.

## Tracking de contacto mediante redirecciones internas

Los clics a WhatsApp, teléfono, mapa, web y redes sociales se registran antes de redirigir al usuario. Esto permite medir interés sin implementar todavía reservas, pagos ni paneles de negocio.

## Galería simple sin JavaScript complejo

La galería del lugar se implementa como grid server-rendered para mantener simplicidad, rendimiento y accesibilidad. No se agregan carruseles, lightbox ni scripts complejos en esta fase.

## Mapa público siempre contextualizado por destino

El mapa se implementa en `/destinos/<slug>/mapa/` para mantener la navegación territorial y evitar mezclar lugares de diferentes municipios. El endpoint filtra por destino activo y por lugares activos con coordenadas.

## Endpoint JSON separado para puntos del mapa

Los puntos se sirven desde `/destinos/<slug>/mapa/puntos/`, permitiendo que el template siga siendo server-rendered y el mapa cargue datos dinámicos con JavaScript simple.

## Leaflet y OpenStreetMap como primera implementación

Se usa Leaflet con OpenStreetMap para el MVP por simplicidad, bajo costo y facilidad de integración. En producción se evaluará un proveedor de tiles dedicado si el tráfico lo exige.

## Datos semilla georreferenciados para validación del mapa

Los lugares ficticios de desarrollo incluyen coordenadas aproximadas para permitir pruebas visuales del mapa, popups, filtros y tracking de contacto. Estas coordenadas son de desarrollo y no representan ubicaciones reales de negocios.

## Eventos contextualizados por destino

Los eventos se implementan dentro de `/destinos/<slug>/eventos/` para mantener la estructura territorial de Ítaca y evitar agendas globales descontextualizadas.

## Categorías de evento como choices en el MVP

Las categorías de eventos se manejan inicialmente como `CharField` con choices para evitar sobreingeniería. Si la agenda crece, se podrá extraer un modelo `EventCategory`.

## Sin tracking de eventos en esta fase

Los enlaces de contacto de eventos pueden ser directos en esta fase. El tracking de eventos se evaluará cuando existan necesidades de analítica más precisas.

## Rutas como planes editoriales por destino

Las rutas se implementan como contenido editorial estructurado, no como cálculo automático de recorridos. Esto permite orientar al turista sin depender de APIs externas ni complejidad prematura.

## Paradas de ruta asociables a lugares

Cada ruta puede tener paradas libres o asociadas a lugares existentes. Esto permite conectar el contenido editorial con el directorio de lugares sin obligar a que todas las paradas sean negocios registrados.

## Sin mapa de ruta en esta fase

El mapa de ruta se excluye para controlar el alcance. Primero se valida la utilidad editorial de las rutas y luego se podrá añadir visualización geográfica.

## Experiencias como actividades concretas por destino

Las experiencias se modelan como actividades individuales asociadas a un destino. Esto las diferencia de las rutas, que organizan varios pasos o paradas.

## Relación opcional entre experiencia y lugar

Una experiencia puede estar vinculada a un lugar existente, pero también puede existir como actividad independiente. Esto permite representar actividades comunitarias, rurales, naturales o culturales sin depender siempre de un establecimiento registrado.

## Sin reservas ni pagos en experiencias

Las experiencias se publican como contenido informativo y de contacto. Reservas, disponibilidad y pagos se excluyen para evitar complejidad prematura.

## Solicitudes públicas sin publicación automática

Las solicitudes de negocios, lugares o experiencias entran como registros pendientes de revisión. Esto evita publicar información incorrecta, duplicada o no verificada.

## Registro global y registro contextual por destino

Ítaca permite registrar una solicitud desde una ruta global o desde un destino específico. Esto mantiene flexibilidad para nuevos destinos y mejora la experiencia del usuario cuando ya está navegando una ciudad o municipio.

## Sin panel público para negocios en esta fase

El MVP permite recibir solicitudes, pero no implementa login ni panel de autogestión para negocios. Esto reduce complejidad y mantiene control editorial inicial.

## Conversión manual y control editorial

Las solicitudes públicas pueden convertirse manualmente en lugares desde el administrador, pero nunca se publican automáticamente. El `Place` creado queda inactivo hasta que un administrador complete la revisión.

## Relación entre solicitud y lugar convertido

`BusinessSubmission` mantiene una referencia opcional a `converted_place` para evitar conversiones duplicadas y conservar trazabilidad entre la solicitud original y el contenido creado.

## No conversión automática de servicios

El campo `services_text` no se transforma automáticamente en entidades `Service`. Esta decisión evita crear servicios duplicados, mal escritos o inconsistentes sin revisión editorial.

## Identidad visual global de Ítaca

Ítaca adopta una identidad visual global basada en la paleta azul profundo, terracota, arena cálida, verde natural, oro suave, blanco cálido y grafito. Esta identidad da coherencia a toda la plataforma y evita que el MVP se perciba como un directorio genérico.

## Tipografía editorial y turística

Playfair Display se usa para títulos y elementos editoriales, mientras que DM Sans se usa para cuerpo, navegación, formularios y componentes funcionales. Esta combinación refuerza una experiencia turística cálida sin sacrificar legibilidad.

## Marca global más identidad local

La marca global de Ítaca mantiene consistencia visual, mientras que cada destino puede aportar acentos locales mediante colores, imágenes y narrativa propia. La identidad del destino complementa la marca nacional, no la reemplaza.

## Consolidación antes de nuevas funcionalidades

Antes de agregar reservas, pagos, reviews o paneles públicos, se consolida la experiencia visual y la navegación del MVP para reducir deuda técnica y mejorar coherencia.

## Refinamiento visual posterior a identidad inicial

La primera aplicación de identidad visual no fue suficiente para alcanzar la calidad visual esperada. Se incorpora una fase de dirección de arte para ajustar jerarquía, composición, espaciado y uso controlado de la paleta oficial.

## Cierre técnico antes de nuevas funcionalidades

Después de completar los módulos principales del MVP, se realiza una fase de consolidación técnica y documentación para estabilizar la base antes de agregar funcionalidades más complejas como reservas, pagos, reviews o autenticación pública.

## Warnings conocidos Wagtail/treebeard

Actualmente `manage.py check` reporta warnings no bloqueantes asociados a compatibilidad futura entre Wagtail/treebeard. No impiden ejecución ni pruebas del MVP. Se revisarán en una fase de actualización de dependencias.

## SEO avanzado server-rendered

Ítaca genera metadata SEO desde vistas server-rendered para mantener control sobre titles, descriptions, canonical URLs, Open Graph y JSON-LD sin depender de renderizado del lado cliente.

## JSON-LD conservador

Los datos estructurados se generan solo con información disponible en el sistema. No se inventan precios, horarios, redes ni ubicaciones. Esto reduce riesgo de datos engañosos para buscadores.

## Schema.org por tipo de contenido

Los tipos de Schema.org se eligen según la naturaleza de cada página: destinos, lugares, eventos, rutas, experiencias y colecciones.

## Sitemap dinámico por contenido activo

El sitemap se genera dinámicamente desde los modelos activos de Ítaca para evitar indexar contenido inactivo, pendiente o administrativo.

## Exclusión de endpoints internos y tracking

`robots.txt` bloquea endpoints JSON internos y rutas de tracking para que los buscadores no indexen URLs técnicas sin valor de contenido.

## Analítica administrativa sin tracking adicional

La primera versión de analítica usa datos ya existentes en el sistema, especialmente clics de contacto, contenidos activos y solicitudes públicas. No se implementa tracking de visitas para evitar complejidad prematura.

## Dashboard staff-only

El panel de analítica se protege con acceso staff para evitar exposición pública de métricas internas.

## Métricas operativas antes que métricas comerciales

En esta fase se priorizan indicadores operativos del MVP: contenido publicado, solicitudes recibidas y clics de contacto. Métricas comerciales más avanzadas se evaluarán después.

## Preparación para producción sin despliegue real

La configuración de producción se documenta y se fortalece sin desplegar todavía en un proveedor específico. Esto permite mantener el proyecto portable entre Railway, Render, Fly.io, VPS u otra infraestructura.

## Healthcheck mínimo

Se agrega `/healthz/` como endpoint simple para verificar que la aplicación responde sin exponer información sensible.

## Media files diferidos

La estrategia definitiva para almacenamiento persistente de imágenes se deja para una fase posterior. En producción real se evaluará Cloudflare R2, S3 compatible o volumen persistente según proveedor.

## Media files persistentes con storage compatible S3

Ítaca prepara almacenamiento externo para archivos subidos por administración, usando una configuración opcional compatible con S3/R2. Esto evita pérdida de imágenes en proveedores con filesystem efímero.

## Static files separados de media files

Los archivos estáticos siguen servidos por WhiteNoise, mientras que media files pueden enviarse a almacenamiento persistente externo. Esta separación mantiene simple el despliegue inicial y evita acoplar assets de aplicación con contenido subido por usuarios/admin.

## CI con PostgreSQL/PostGIS

El pipeline de integración continua usa PostgreSQL/PostGIS en lugar de SQLite para mantener fidelidad con el entorno real de Ítaca, especialmente por el uso de GeoDjango y campos geográficos.

## CI antes de despliegue automático

Antes de implementar despliegue automático, se agrega una capa de validación continua para reducir riesgo de integrar cambios con tests fallidos, migraciones pendientes o errores en assets.

## Script de arranque para staging y producción

Se define `scripts/start.sh` como punto de entrada portable para ejecutar migraciones, collectstatic y Gunicorn en entornos de staging o producción.

## Separación entre CI y despliegue

El proyecto mantiene CI sin despliegue automático. El despliegue se configurará en una fase posterior cuando se elija proveedor y estrategia de secrets.

## Staging antes de producción

Antes de publicar Ítaca en producción, se preparará un entorno de staging para validar configuración, dominio, media files, Site domain, sitemap, robots y administración.

## Slugs únicos por destino en lugares

Los lugares usan slug único por destino, permitiendo que diferentes ciudades tengan negocios o lugares con nombres similares sin conflicto global. La URL pública futura conserva la estructura `/destinos/<destination_slug>/lugares/<place_slug>/`.

## Uso de PointField

Los modelos territoriales usan `PointField` para preparar búsquedas geográficas, mapas y funcionalidades futuras de proximidad. Las coordenadas simples `latitude` y `longitude` se mantienen para edición sencilla y se sincronizan con el punto geoespacial.

## Uso de Docker para desarrollo geoespacial

GeoDjango depende de librerías nativas como GDAL, GEOS y PROJ. Docker se define como el camino recomendado de desarrollo para mantener PostgreSQL/PostGIS y esas dependencias geoespaciales de forma consistente entre máquinas.

## Uso de Django Templates + HTMX

La interfaz pública se construye con Django Templates para priorizar SEO, rendimiento y simplicidad operativa. HTMX queda preparado para interacciones puntuales futuras, evitando una SPA y manteniendo HTML server-rendered como base.

## URLs con `destination_slug`

Las URLs públicas futuras deben incluir el destino, por ejemplo `/destinos/<destination_slug>/lugares/<place_slug>/`. Esto evita lugares o eventos descontextualizados, mejora la estructura SEO y refuerza la arquitectura multi-destino.

## No implementar reservas en el MVP inicial

El MVP se enfoca en descubrimiento turístico, contenido administrable y visibilidad local. Reservas, pagos, favoritos, reviews y monetización se excluyen para evitar complejidad prematura y mantener una base limpia para crecer.

## Admin Wagtail y admin Django separados

Wagtail queda disponible en `/admin/` para gestión editorial. El admin clásico de Django queda en `/django-admin/` para tareas técnicas y administrativas internas.

## El evento como punto de entrada al viaje

Los eventos pasan a ser uno de los principales mecanismos de descubrimiento de Ítaca. Su página individual conecta programación, destino, lugares, rutas y experiencias para ayudar a convertir la asistencia en un viaje completo.

## Programación estructurada

La programación no se almacena como un único bloque de texto. `EventDay` y `EventProgramItem` permiten representar días, horarios, escenarios y actividades individualmente. El HTML público se renderiza en servidor y filtra días y actividades inactivos.

## Trazabilidad editorial

Los eventos pueden registrar fuente, URL y fecha de última verificación para diferenciar información editorial confirmada de contenido pendiente de validación. El badge público de verificación solo aparece cuando `verification_status` es `verified`.

## Jerarquía territorial no obligatoria

Aunque los eventos pertenecen a un destino, el usuario no debe navegar obligatoriamente Región → Departamento → Municipio → Evento para descubrirlos. Las siguientes fases implementarán descubrimiento directo desde home y búsqueda.

## Admin de programación sin dependencias anidadas

Django Admin gestiona `EventDay` como inline del evento y `EventProgramItem` como inline del día, además de ofrecer administradores independientes. Se evita instalar una dependencia de nested inlines y se prioriza estabilidad editorial.

## Home como radar temporal

La home deja de ser una portada institucional estática y ordena el descubrimiento por urgencia temporal: primero eventos en curso, luego el fin de semana actual o siguiente y después los próximos 30 días. Un evento solo puede aparecer en el bloque de mayor prioridad que le corresponda.

## Ventana editorial de fin de semana

El fin de semana se representa como viernes a domingo usando la fecha local configurada en Django. De lunes a jueves se toma la próxima ventana; de viernes a domingo se conserva la ventana actual. La inclusión usa solapamiento de rangos y trata un `end_date` vacío como evento de un solo día.

## Búsqueda federada simple

La búsqueda global consulta de forma independiente los modelos activos de eventos, destinos, lugares, rutas y experiencias, y agrupa resultados server-rendered. Se limita la consulta del usuario y cada grupo para evitar cargas indiscriminadas; no se incorpora un motor externo ni SQL manual en esta fase.

## Región como atributo directo del destino

`Destination.region` usa seis choices estables para permitir acceso directo por territorio. Es opcional para mantener compatibilidad con destinos existentes y no reemplaza departamento ni municipio.

## Navegación territorial plana

La interfaz ofrece región, departamento, destino y búsqueda como entradas paralelas. La taxonomía territorial organiza el contenido, pero no obliga al usuario a atravesar Región → Departamento → Municipio antes de descubrir un evento o plan.

## Datos reales separados de la semilla

`seed_itaca_base` continúa siendo exclusivamente una semilla ficticia de desarrollo. Los datos reales se gestionan mediante archivos editoriales versionados en `data/editorial/`, lo que mantiene trazabilidad y permite revisar cada cambio antes de importarlo.

## Fuentes múltiples por evento

`EventSource` permite que fechas, programación, artistas, movilidad o información práctica tengan fuentes diferentes. `Event.source_name`, `source_url` y `last_verified_at` se conservan como compatibilidad y resumen de la fuente principal.

## Programación parcial explícita

Una agenda incompleta se marca `partial` y la interfaz lo comunica. La ausencia de una hora o actividad confirmada no se rellena mediante inferencia.

## Importación idempotente y no destructiva

Los eventos se identifican por destino y slug; los días por evento y fecha; las fuentes por evento y URL; y las actividades por día, hora, título y escenario. Si solo cambia la hora, una coincidencia única por día, título y escenario permite actualizarla. Los campos omitidos se conservan y la agenda solo elimina actividades cuando `replace_program` es `true`.

## Sin verificación automática ni scraping

Importar una fuente oficial no cambia automáticamente `verification_status`: el estado proviene del archivo curado o de una decisión administrativa. La investigación sigue bajo control editorial; no hay crawler, scraping ni descarga automática de imágenes.

## Assets editoriales locales y trazables

Los pósteres y paisajes autorizados se conservan en `data/editorial/assets/` y el JSON decide cuál cumple el rol `cover` o `hero`. El importador restringe las rutas al proyecto y copia cada archivo al storage de media con un hash corto de contenido. Así se reutilizan los `ImageField` existentes, la importación es idempotente y los binarios fuente continúan revisables sin mezclar contenido editorial con `static/` ni con la semilla ficticia.

## Agenda contextual calculada en lectura

Los estados `ahora`, `en unas horas`, `más tarde` y `finalizada` no se guardan. La vista los calcula con la fecha, hora y zona horaria actuales. Un `end_time` anterior o igual al inicio representa una actividad que termina durante la madrugada siguiente. Esto evita estados editoriales obsoletos y prepara la interfaz para futuras interacciones sin introducir asistencia ni agenda personal.

## Selector diario server-rendered

La selección de día usa el parámetro GET `dia=YYYY-MM-DD`. Durante el evento se prioriza hoy; antes del evento, el primer día futuro; después, el último. Se conserva navegación accesible, enlaces compartibles y funcionamiento sin JavaScript.

## Recorridos textuales antes de geometrías

`EventProgramItem` incorpora `slug`, `start_point`, `end_point` y `route_summary`. Esta base representa desfiles y cabalgatas con trazabilidad editorial sin adelantar `LineString`, mapas interactivos o geolocalización. El slug estable mejora anclas e idempotencia cuando cambia el título visible.

## Completitud y verificación son ejes separados

Colonias puede tener `program_status=complete` porque la agenda proporcionada está completamente estructurada y, al mismo tiempo, `verification_status=needs_review` mientras falta una URL primaria oficial directa. La interfaz no confunde completitud de carga con fuerza de la evidencia pública.

## Actividades navegables

Solo las actividades con suficiente valor informativo activan `has_detail_page`. Una presentación breve puede permanecer únicamente en la agenda; un desfile, cabalgata, procesión o carrera puede tener micro-landing propia sin convertirse en un evento Schema.org separado.

## Recorrido textual separado de geometría

`route_summary` describe editorialmente el trayecto y siempre puede publicarse sin mapa. `route_geometry` representa exclusivamente una `LineString` GIS real en SRID 4326; `start_location` y `end_location` son puntos geográficos y no sustituyen `start_point` y `end_point`, que siguen siendo nombres legibles.

## Geometrías únicamente verificadas

Ítaca no infiere coordenadas a partir de pósteres, imágenes, nombres de calles ni geocodificación automática. Un mapa de recorrido solo aparece cuando la geometría fue cargada explícitamente y validada. Los cinco recorridos iniciales de Colonias permanecen sin geometría.

## Leaflet y OpenStreetMap para actividades

Las micro-landings reutilizan Leaflet 1.9.4 y los tiles de OpenStreetMap ya presentes. El endpoint entrega GeoJSON sin HTML y el navegador construye la línea, los marcadores diferenciados y los popups escapados.

## Mapas como complemento accesible

La ruta, los extremos, la distancia y las notas esenciales se presentan fuera del mapa. Los fallos de carga conservan el recorrido textual y ningún dato crítico depende exclusivamente de interacción geográfica.
