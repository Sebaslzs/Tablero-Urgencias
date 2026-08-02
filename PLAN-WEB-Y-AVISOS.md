Plan — Tablero público en la web del hospital + avisos rotativos
Fecha: 1 de agosto de 2026.
Alcance: dos pedidos de Sebastián sobre la V1 del Tablero de Urgencias HSRG: (1) que el tablero público —no el formulario del personal— también se pueda ver desde hospitalgirardota.gov.co, un proyecto independiente; y (2) que el panel de avisos del personal sea más grande y permita publicar novedades de forma constante, no solo una nota puntual.
Este documento es un plan, no una implementación: describe la arquitectura recomendada, las alternativas descartadas y por qué, y el orden de trabajo sugerido. Nada del código actual se modificó al prepararlo.

## Lo que encontré de hospitalgirardota.gov.co

Antes de proponer cómo conectar los dos sistemas, revisé el sitio real. Es un WordPress (lo declara su propio `meta-generator`) publicado en el dominio institucional `.gov.co`, con un aviso activo en portada de que están actualizando el sitio. Esto importa para el plan por tres razones. Primero, es casi seguro que **no vive en la misma red que el PC de urgencias**: un `.gov.co` de este tipo normalmente lo aloja una agencia o un proveedor de hosting externo contratado por el municipio o el hospital, no un servidor físico dentro del edificio. Segundo, el sitio ya tiene precedente de enlazar sistemas externos independientes: `intranet.hospitalgirardota.gov.co` como subdominio propio, y `hospitalgirardota.imexhs.com` —un portal de radiología de un proveedor externo (Imexhs)— enlazado directamente desde el menú principal. Es decir, la idea de "un sistema aparte que se conecta desde la web principal" no sería nueva para ellos operativamente. Tercero, que el sitio esté en plena actualización ahora mismo puede ser una buena oportunidad para coordinar el espacio del tablero con quien esté trabajando en el rediseño, en vez de sumarlo después.

## Por qué "abrir un puerto" en la red del hospital no es el camino más seguro

La idea intuitiva —abrir un puerto en el router de urgencias para que la web del hospital consulte el API directamente— tiene tres problemas concretos, no solo una preferencia de estilo:

Primero, como la web vive fuera de la red del hospital, esto no es "abrir un puerto en la red local": es exponer el PC de urgencias a **todo internet**, no solo a hospitalgirardota.gov.co. Cualquiera podría encontrarlo, no solo la web del hospital.

Segundo, hospitalgirardota.gov.co se sirve por HTTPS. Un navegador moderno bloquea por defecto que una página HTTPS incruste (`iframe`) contenido servido por HTTP simple —es la política de "contenido mixto"—, así que el tablero tendría que quedar accesible por HTTPS con un certificado válido para poder incrustarse ahí, algo que hoy no existe (el piloto corre en `http://localhost:8000` / `http://IP-DEL-PC:5173`, sin certificado).

Tercero, y el más importante: la auditoría que hicimos hace unos días encontró que el sistema corre con secretos por defecto (`TABLERO_JWT_SECRETO`, `TABLERO_ADMIN_CLAVE`) sin ninguna verificación que impida operarlo así, sin límite de intentos de login, y sirviendo el frontend con el servidor de desarrollo de Vite en vez de un build de producción. Esas debilidades son tolerables —aunque conviene corregirlas igual— mientras el sistema solo es alcanzable desde la red del hospital. Si el mismo PC queda expuesto a internet sin corregir eso primero, cualquiera en el mundo podría intentar adivinar la clave por defecto contra un servicio ya identificado como "tablero de urgencias de un hospital público colombiano". No es un riesgo hipotético: es exactamente el tipo de exposición para la que esos hallazgos ya avisaban.

Hay que sumar un problema técnico adicional, independiente de la seguridad: muchos proveedores de internet residenciales o institucionales pequeños en Colombia usan CGNAT (varias direcciones internas comparten una sola IP pública), lo que en la práctica **impide** abrir un puerto hacia adentro sin importar qué tan bien configurado esté el router del hospital. Esto solo lo puede confirmar quien administra el contrato de internet del hospital.

## Arquitectura recomendada: un enlace de "solo lectura hacia afuera", no una puerta de entrada

En vez de abrir un puerto para que el mundo entre al PC de urgencias, la alternativa más segura es que sea el propio PC el que **envíe** —cada 20 segundos, igual que ya se refresca el tablero hoy— una copia del estado público (los mismos datos que ya expone `GET /api/publico/estado` y `GET /api/publico/serie`, ningún dato del formulario ni credenciales) hacia un pequeño servicio intermedio alojado en internet. Esa conexión sale siempre desde adentro hacia afuera: no requiere abrir ningún puerto entrante en el router del hospital, no importa si hay CGNAT, y lo único que queda expuesto a internet es un espejo de lo que ya es público hoy en la pantalla de la sala de espera —nunca el login, nunca `/api/admin/*`.

```
┌────────────────────┐   empuja estado cada 20 s   ┌──────────────────────┐   iframe HTTPS   ┌───────────────────────┐
│ PC de urgencias      │ ──────────────────────────► │ Servicio intermedio   │ ◄──────────────── │ hospitalgirardota.gov.co │
│ (FastAPI + SQLite,    │   solo lectura, con clave    │ ("relay"), en internet │                  │ (WordPress)             │
│ dentro de la red del  │   compartida, sin abrir       │ guarda el último       │                  │                         │
│ hospital)             │   ningún puerto de entrada    │ estado y lo sirve      │                  │                         │
└────────────────────┘                              └──────────────────────┘                  └───────────────────────┘
```

Concretamente, esto son dos piezas nuevas y pequeñas, no un rediseño:

Un módulo de "publicador" en el backend actual (por ejemplo `backend/app/services/publicador.py`), una tarea en segundo plano que cada 20 s arma el mismo objeto que hoy devuelve `/api/publico/estado` y lo envía por `POST` a la URL del relay, con una clave compartida en el header (una variable de entorno nueva, del mismo estilo que `TABLERO_JWT_SECRETO`). Si el relay no responde (por ejemplo, si se cae internet en el hospital), el tablero local sigue funcionando exactamente igual: esto es un añadido, nunca una dependencia para que la pantalla de la sala de espera funcione.

Un servicio muy pequeño, nuevo, alojado en internet (el "relay"): recibe ese `POST`, valida la clave compartida, guarda el último estado en memoria o en un archivo, y lo sirve en dos formas: como JSON en una ruta pública (`GET /estado`), y como la misma pantalla visual del tablero (reutilizando el build de `frontend/dist` tal cual, apuntado a leer de ese JSON en lugar de llamar directamente al backend del hospital). Es, en esencia, una copia reducida y de solo lectura del backend actual: mismo lenguaje (Python/FastAPI), sin base de datos de usuarios, sin lógica de cálculo —solo recibe y repite.

## Dónde alojar el relay

No hace falta nada elaborado. Tres opciones concretas, de más a menos control:

Un servidor pequeño en la nube (DigitalOcean, Hetzner, Vultr) de unos US$4–6 al mes: control total, se instala el mismo FastAPI casi sin cambios, y se le pone un certificado HTTPS gratuito con Let's Encrypt. Es la opción más predecible.

Un plan gratuito de un servicio como Render o Fly.io: costo cero, HTTPS incluido automáticamente, pero hay que revisar sus límites (algunos "duermen" la aplicación sin tráfico, lo que en este caso no debería pasar porque el hospital empuja datos cada 20 s, pero conviene probarlo antes de depender de eso).

Pedirle a quien administra hospitalgirardota.gov.co técnicamente que sume un subdominio (por ejemplo `urgencias.hospitalgirardota.gov.co`) apuntando al relay, igual que ya existe `intranet.hospitalgirardota.gov.co`. Esto no cambia la arquitectura, solo la vuelve más prolija de cara al usuario final (una URL institucional en vez de una externa).

## Cómo quedaría en la web del hospital

Al ser WordPress, incrustar el resultado final es lo más simple de todo el plan: un bloque de "HTML personalizado" en la página que se elija, con un `<iframe src="https://[dominio-del-relay]/tablero" style="width:100%; height:700px; border:0;">`. No requiere ningún plugin nuevo. Esa es la parte que le corresponde a quien administra la web —probablemente el equipo de Comunicaciones que el propio README del proyecto ya identificaba como uno de los que debía revisar el piloto antes de publicarlo, junto con dirección médica y jurídica.

## Requisitos de seguridad antes de conectar cualquier cosa a internet

Dado que esto amplía la exposición de LAN-del-hospital a internet, los siguientes puntos —hallazgos "Alta" y "Media" de la auditoría— dejan de ser una mejora deseable y pasan a ser un prerrequisito real, incluso con la arquitectura de "empuje hacia afuera" recomendada, porque el PC de urgencias seguiría siendo alcanzable desde la red del hospital con las mismas debilidades:

Cambiar `TABLERO_JWT_SECRETO` y `TABLERO_ADMIN_CLAVE` de sus valores por defecto antes de que el proyecto tenga cualquier tipo de proyección hacia afuera. Añadir un límite de intentos al login. Servir el frontend con `npm run build` + FastAPI en vez del servidor de desarrollo de Vite (los pasos ya están en el README, en la sección "Un solo proceso"). La clave compartida entre el hospital y el relay (para el `POST` de "publicador") debe ser un secreto igual de serio que los anteriores, no un valor de ejemplo.

## Alternativa sin montar nada nuevo

Si se prefiere no operar una pieza adicional en internet, existe una alternativa: pedirle a quien aloja hospitalgirardota.gov.co que configure un reverse proxy desde un subdominio hacia la IP pública del hospital directamente. Funcionalmente es parecido a "abrir un puerto" (opción que desaconsejé arriba): sigue exponiendo el PC de urgencias a internet, solo que la gestión del proxy y del certificado queda del lado del proveedor de hosting en vez de un servidor nuevo propio. Sigue dependiendo de que el hospital tenga IP pública fija (no CGNAT) y sigue requiriendo los mismos prerrequisitos de seguridad de la sección anterior. La menciono por completitud, pero el enfoque de "empuje hacia afuera" es más seguro porque nunca abre una puerta de entrada al PC de urgencias.

## Parte 2 — Avisos rotativos del personal

### Qué cambia respecto a hoy

Hoy el panel "Por qué el servicio está así" (`PanelNota.tsx`) mezcla dos cosas de origen distinto: los mensajes automáticos que arma `explicar_saturacion()` a partir de las cifras (esos quedan igual, no hay que tocarlos), y una sola nota manual (`notas`) que vive pegada a cada registro numérico en la tabla `Registro`. Ese acoplamiento es la razón por la que hoy no se puede "avisar constantemente": cada vez que el jefe de turno actualiza el conteo de pacientes o personal —cada 30 a 60 minutos, según `OPERACION.md`— si no vuelve a escribir la nota, esta desaparece del tablero, porque el formulario la precarga vacía a propósito en cada carga (`Formulario.tsx`, `CAPTURA_VACIA.notas = ''`). Un aviso y una cifra son cosas distintas y deberían poder cambiar de forma independiente.

### Modelo de datos propuesto

Una tabla nueva, separada de `Registro`, por ejemplo `Aviso`: `id`, `texto` (con un límite generoso pero acotado, unos 200–280 caracteres para que se lea bien a distancia), `creado_en`, `creado_por` (a diferencia de `Parametros`, que la auditoría señaló sin autoría, esta sí la llevaría desde el diseño), `activo` (para poder ocultar un aviso sin borrarlo), y opcionalmente `expira_en` para que un aviso que el personal olvidó quitar desaparezca solo pasado cierto tiempo, en vez de quedar pegado en pantalla por error.

### Endpoints propuestos

En el router de administración (autenticado, igual que hoy): `POST /api/admin/avisos` para crear, `GET /api/admin/avisos` para listar y gestionar los propios, `PATCH /api/admin/avisos/{id}` para activar/desactivar o editar, `DELETE /api/admin/avisos/{id}` para borrar. En el router público (sin autenticación, igual que el resto de `/api/publico/*`): `GET /api/publico/avisos`, que devuelve solo los avisos activos (texto e id, nada de autoría) para que el tablero los muestre.

### Cambios en pantalla

`PanelNota` (podría renombrarse a `PanelAvisos`) mantiene arriba los mensajes automáticos como hoy, y reemplaza abajo la única "nota del equipo" por una tarjeta más grande que rota entre los avisos activos —unos 8 segundos cada uno, con un punto indicador de posición si hay más de uno, y sin rotar si solo hay uno—. Esto además conecta con algo que el propio README ya señalaba como pendiente ("cuando se defina el televisor y la distancia de lectura, conviene subir la escala tipográfica"): es el momento natural de agrandar la tipografía de esta tarjeta en particular, ya que va a concentrar la comunicación más directa hacia quien espera.

### Cambios en el formulario del personal

Gestionar avisos no debería obligar a tocar las cifras de pacientes o personal. Lo más simple es una sección aparte, separada del formulario de registro numérico —podría vivir en la misma pantalla de `Formulario.tsx`, en una pestaña o bloque propio—, donde el turno pueda escribir un aviso nuevo, ver los que están activos, y desactivarlos, sin que eso publique un registro de saturación.

## Fases sugeridas

Conviene no hacer las dos partes de una vez. Primero los avisos rotativos: no tocan la red ni la seguridad, es una mejora de valor inmediato para el personal, y es un cambio contenido dentro del proyecto actual. Segundo, cerrar los hallazgos de seguridad "Alta" y "Media" de la auditoría (secretos por defecto, límite de login, build de producción): esto ya conviene hacerlo exista o no el plan de la web, y es prerrequisito real antes del tercer paso. Tercero, recién ahí montar el relay y coordinar con quien administra hospitalgirardota.gov.co la incrustación del iframe.

## Antes de empezar, esto lo tiene que resolver alguien del hospital, no yo

Quién administra técnicamente hospitalgirardota.gov.co (agencia externa o alguien de sistemas del hospital) — de esa persona depende si se puede sumar un subdominio propio o si el iframe apunta directo a la URL del relay. Si la conexión a internet del PC de urgencias tiene IP pública fija o usa CGNAT — de eso depende si la alternativa de la sección "Alternativa sin montar nada nuevo" es siquiera posible algún día. Y, como ya señalaba el propio README del proyecto, la revisión de dirección médica, jurídica y comunicaciones antes de que cualquier información del servicio de urgencias —aunque sea agregada y sin datos de pacientes— aparezca en un canal público institucional como la web del hospital.
