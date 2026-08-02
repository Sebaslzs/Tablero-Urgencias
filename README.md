# Tablero de Urgencias — ESE Hospital San Rafael de Girardota

**Versión:** V1 piloto · julio 2026

Aplicación para mostrar el estado del servicio de urgencias en tiempo real. El personal
autorizado registra los datos del momento en un formulario; el sistema calcula un índice de
saturación ponderado por nivel de triage; y una pantalla pública lo muestra de inmediato.

Esta primera versión está pensada sobre todo para proyectarse **dentro del servicio de
urgencias** (sala de espera o área visible al público), no todavía para la página web del
hospital. Los textos están redactados en tono cercano, para quien espera, no como un informe
técnico.

```
┌─────────────────────┐     POST /api/admin/registros     ┌──────────────────┐
│  Formulario         │ ───────────────────────────────► │  FastAPI +       │
│  (personal)         │                                   │  SQLite          │
└─────────────────────┘                                   │                  │
                                                          │  índice EDWIN    │
┌─────────────────────┐     GET /api/publico/estado       │  extendido       │
│  Tablero (pantalla) │ ◄─────────────────────────────── │                  │
│  refresco cada 20 s │                                   └──────────────────┘
└─────────────────────┘
```

## Qué incluye esta versión

| Pieza | Descripción |
|---|---|
| Formulario interno | Captura de triage I–V, médicos, enfermería, auxiliares y camillas |
| Cálculo | Índice de saturación tipo EDWIN extendido, configurable |
| Tablero público | Una sola pantalla sin desplazamiento (desde 1024 px de ancho) |
| Semáforo | Luz en el encabezado: fija en verde; parpadea más rápido cuanto más crítica |
| Historial | Cada guardado apila un registro; nunca sobrescribe el anterior |
| Serie 24 h | Curva de tendencia del índice en las últimas horas |
| Logo institucional | `frontend/public/logo-san-rafael.png` (encabezado, acceso y favicon) |
| Avisos rotativos | El personal publica avisos independientes del conteo; el tablero los rota si hay más de uno |

**No incluido todavía:** integración con historia clínica, biométrico de personal, sensores,
reporte al CRUE, publicación en la web institucional, análisis histórico con CIE-10. El plan para
la publicación en la web institucional está en
[PLAN-WEB-Y-AVISOS.md](PLAN-WEB-Y-AVISOS.md) — todavía no implementado a propósito.

---

## Requisitos

Este piloto corre en un PC del área. Instalar una sola vez:

- Python 3.11 o superior
- Node.js 20 o superior

En Windows, con winget:

```powershell
winget install --id Python.Python.3.12 -e --scope user
winget install --id OpenJS.NodeJS.LTS -e
```

Cerrar y volver a abrir la terminal después de instalar, para que `python` y `npm` queden en el PATH.

## Instalación

```powershell
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Base de datos: parámetros, usuario del jefe y 24 h de datos de ejemplo
python -m app.seed --demo

# Frontend (otra terminal)
cd frontend
$env:NODE_OPTIONS = '--use-system-ca'
npm install --no-fund --no-audit
npm rebuild esbuild --foreground-scripts
```

Dos detalles propios de la red y del PC del hospital:

1. La red inspecciona TLS. Sin `$env:NODE_OPTIONS = '--use-system-ca'`, npm falla con
   `UNABLE_TO_VERIFY_LEAF_SIGNATURE`.
2. npm no ejecuta scripts de instalación por defecto, y Vite no arranca sin el binario de
   esbuild; por eso el `npm rebuild esbuild`.

Los scripts `iniciar-api.ps1` e `iniciar-tablero.ps1` (en la raíz del proyecto) ya hacen esto
automáticamente.

`python -m app.seed` **sin** `--demo` crea solo parámetros y usuario, sin datos de ejemplo.
Eso es lo que se usa cuando ya se va a operar de verdad.

**Usuario inicial:** `jefe.urgencias` / `urgencias2026`. Cambiarlo antes de usarlo con personal
real (variables de entorno más abajo) y volver a correr el seed sobre una base limpia.

## Arranque diario

La forma más simple: dos scripts en la raíz del proyecto, cada uno en su ventana.

```powershell
.\iniciar-api.ps1        # Terminal 1 — API en el puerto 8000
.\iniciar-tablero.ps1    # Terminal 2 — tablero en el puerto 5173
```

O a mano:

```powershell
# Terminal 1 — API
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 2 — tablero
cd frontend
$env:NODE_OPTIONS = '--use-system-ca'
npm run dev
```

| Qué | Dónde |
|---|---|
| Tablero público | http://localhost:5173/ o http://localhost:5173/tablero |
| Formulario del personal | http://localhost:5173/admin/login → /admin/registro |
| Documentación interactiva del API | http://localhost:8000/docs |
| Chequeo de salud | http://localhost:8000/api/salud |

Para que otros equipos de la red del hospital vean el tablero durante el piloto, abrir
`http://IP-DEL-PC:5173/` (Vite escucha en toda la red; puede hacer falta permitir el puerto en
el firewall de Windows).

### Pantalla completa en el servicio

En el televisor o monitor del área, abrir el tablero en el navegador y pulsar **F11** (pantalla
completa). Evitar que el monitor se apague: en Windows, Configuración → Sistema → Energía →
poner “Cuando esté enchufado, apagar la pantalla” en **Nunca**.

El enlace de acceso del personal **no** aparece en el tablero público a propósito: en una
pantalla de sala de espera no conviene anunciar la ruta de administración. Quien captura datos
entra por `/admin/login`.

---

## Cómo se usa el formulario (personal)

1. Entrar a http://localhost:5173/admin/login con el usuario autorizado.
2. Completar triage I–V, personal en turno y camillas. El formulario precarga el último
   registro para no reescribir lo que casi no cambia (médicos, camillas totales).
3. Mientras se digita, aparece una **vista previa** del índice y del color de alerta.
4. Pulsar **Publicar en el tablero**. El tablero público se actualiza solo en menos de 20 s.
5. Los avisos para la comunidad se publican aparte, en su propia sección de esa misma pantalla
   (no hace falta volver a contar pacientes para avisar algo). Salen en el panel “Por qué el
   servicio está así”, rotando si hay más de uno activo. Sin datos que identifiquen a ningún
   paciente.

Guía corta para el turno: [OPERACION.md](OPERACION.md).

---

## Cómo se calcula la saturación

Toda la lógica está en [backend/app/services/saturacion.py](backend/app/services/saturacion.py).
Los valores son **configurables**, no están incrustados de forma fija en el código de operación.

### Carga (numerador)

Suma de pacientes ponderada por nivel de triage (estructura EDWIN, Res. 5596 de 2015). El
aumento de peso es **exponencial**, no lineal: un paciente de triage I no cuesta “un poco más”
que uno de triage V.

| Nivel | Peso inicial |
|---|---|
| I | 32 |
| II | 16 |
| III | 4 |
| IV | 2 |
| V | 1 |

Existe también el perfil `edwin_lineal` (I=5 … V=1) para comparar contra la literatura original.

### Capacidad (denominador)

En vez de inventar equivalencias médico ↔ enfermera ↔ auxiliar, se calculan tres razones y se
toma la **peor**. El servicio está tan saturado como su recurso más escaso, y el tablero puede
decir *cuál* es el cuello de botella.

```
r_medicos    = carga / (médicos × carga de referencia por médico)
r_enfermeria = carga / ((enfermeras + auxiliares) × carga de referencia por unidad)
r_camillas   = carga / (camillas disponibles × carga de referencia por camilla)

índice = máximo de las tres
```

Las camillas disponibles tienen un **piso de 1**: al 100 % de ocupación el índice tiene que
seguir siendo un número válido, que es justo cuando más importa.

Cargas de referencia iniciales: **30** por médico, **15** por unidad de enfermería y **40** por
camilla disponible. La de camillas es más alta a propósito, porque el denominador son las
camillas *libres*, que se reducen justo cuando la carga sube; sin ese ajuste el término de
camillas dominaría el índice. Es el parámetro menos intuitivo y el primero que hay que revisar
con datos reales del servicio.

### Alertas

| Alerta | Índice (inicial) | Faro en el encabezado |
|---|---|---|
| Verde — Normal | &lt; 1,5 | Luz fija |
| Amarilla — Alerta temprana | 1,5 – 2,0 | Parpadeo lento (2,2 s) |
| Naranja — Alta saturación | 2,0 – 2,5 | Parpadeo medio (1,4 s) |
| Roja — Colapso / riesgo | ≥ 2,5 | Parpadeo rápido (0,9 s) + halo |

El nivel siempre se nombra en texto: el parpadeo nunca es el único indicio. Con
`prefers-reduced-motion` la luz queda fija.

### Calibración con el equipo clínico

Los umbrales vienen de EDWIN (calibrados en otro hospital) y los pesos son una propuesta. Hay
que ajustarlos con datos propios.

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.escenarios
```

Imprime el índice, la alerta y el recurso limitante para varios escenarios típicos (incluye
paciente en triage I y cero camillas libres).

Los valores en operación se cambian **sin tocar código**, con `PUT /api/admin/parametros`
(documentado en http://localhost:8000/docs): pesos por nivel, cargas de referencia, piso de
camillas y los tres umbrales.

Recomendación: durante las primeras semanas, correr el cálculo en paralelo con la percepción
del personal del turno y ajustar desde ahí.

---

## El tablero público

Composición en una sola pantalla (`100dvh`, sin scroll a partir de 1024 px de ancho):

```
┌ BarraSuperior: logo │ servicio │ Faro + actualizado + auto 20 s ─────────┐
├─────────────────────────────┬────────────────────────────────────────────┤
│ PanelEstado (gradiente)     │ TiraIndicadores (navy, 4 cifras)           │
├──────────────┬──────────────┴────────┬───────────────────────────────────┤
│ PanelTriage  │ PanelPersonal         │ PanelCamillas                     │
│ (columnas)   │                       │                                   │
├──────────────┴───────────────┬───────┴───────────────────────────────────┤
│ GraficoTendencia 24 h        │ PanelNota (por qué + avisos del equipo)  │
├──────────────┬───────────────┴──────────────┬────────────────────────────┤
│ Aviso 123    │ Niveles de triage            │ Atención por gravedad      │
└──────────────┴──────────────────────────────┴────────────────────────────┘
```

Por debajo de 1024 px la rejilla se apila en una columna y aparece desplazamiento: doce
paneles no caben en un celular. Cuando el piloto pase a la web del hospital, esa vista
angosta será la que usará la comunidad desde el teléfono.

### Mensajes

Los textos del tablero y los mensajes que arma el backend (`explicar_saturacion`) están
escritos en primera persona y tono cercano (“estamos atendiendo…”, “gracias por su
paciencia”), pensados para quien espera en la sala. El panel de triage usa un **gráfico de
columnas** por nivel; la leyenda del pie explica qué significa cada color.

Si un registro lleva más de 90 minutos sin actualizarse, el tablero avisa que el dato está
desactualizado.

---

## API (resumen)

Documentación interactiva completa: http://localhost:8000/docs

| Método | Ruta | Auth | Para qué |
|---|---|---|---|
| GET | `/api/salud` | No | Chequeo de que el proceso está vivo |
| GET | `/api/publico/estado` | No | Estado actual para el tablero |
| GET | `/api/publico/serie` | No | Serie de las últimas 24 h |
| GET | `/api/publico/avisos` | No | Avisos activos para rotar en el tablero |
| POST | `/api/auth/login` | No | Entrar al formulario (5 intentos/minuto por IP) |
| GET | `/api/auth/yo` | Sí | Usuario de la sesión actual |
| POST | `/api/admin/registros` | Sí | Publicar un registro nuevo |
| GET | `/api/admin/registros` | Sí | Historial reciente |
| GET | `/api/admin/ultimo` | Sí | Último registro (precarga del formulario) |
| POST | `/api/admin/previsualizar` | Sí | Calcular índice sin guardar |
| GET / PUT | `/api/admin/parametros` | Sí | Leer o cambiar pesos, umbrales y referencias |
| POST | `/api/admin/avisos` | Sí | Publicar un aviso |
| GET | `/api/admin/avisos` | Sí | Listar avisos propios (activos e inactivos) |
| PATCH | `/api/admin/avisos/{id}` | Sí | Editar, activar o apagar un aviso |
| DELETE | `/api/admin/avisos/{id}` | Sí | Borrar un aviso |

El tablero público **no** pide autenticación. Solo el formulario y los parámetros.

---

## Variables de entorno

Todas son opcionales; los valores por defecto sirven para el piloto local.

| Variable | Para qué | Valor por defecto |
|---|---|---|
| `TABLERO_DB` | Ruta del archivo SQLite | `backend/data/urgencias.db` |
| `TABLERO_JWT_SECRETO` | Firma de las sesiones | valor de desarrollo (**cambiar en producción**) |
| `TABLERO_JWT_HORAS` | Vigencia de la sesión | `12` |
| `TABLERO_ADMIN_USUARIO` | Usuario del formulario | `jefe.urgencias` |
| `TABLERO_ADMIN_CLAVE` | Clave del formulario | `urgencias2026` |
| `TABLERO_ADMIN_NOMBRE` | Nombre que ve el usuario | `Jefe de Urgencias` |
| `TABLERO_CORS` | Orígenes permitidos | `http://localhost:5173,http://127.0.0.1:5173` |

Ejemplo en PowerShell antes de arrancar el API:

```powershell
$env:TABLERO_ADMIN_CLAVE = 'clave-nueva-segura'
$env:TABLERO_JWT_SECRETO = 'cadena-larga-aleatoria'
```

---

## Estructura del proyecto

```
├── iniciar-api.ps1              arranca el backend (crea .venv si falta)
├── iniciar-tablero.ps1          arranca Vite (NODE_OPTIONS + esbuild)
├── iniciar-produccion.ps1       opcional: compila el frontend y sirve todo desde el backend
├── OPERACION.md                 guía corta para el personal del turno
├── PLAN-WEB-Y-AVISOS.md         plan (sin implementar) para publicar el tablero en la web del hospital
├── tablero-urgencias-hsrg-conceptos.md   conceptos de diseño del proyecto
├── backend/
│   ├── requirements.txt
│   ├── data/                    urgencias.db (SQLite; no va a git)
│   └── app/
│       ├── main.py              FastAPI, CORS, limite de login y montaje del build de React
│       ├── config.py            variables de entorno
│       ├── db.py                motor SQLAlchemy y sesiones
│       ├── limitador.py         limite de intentos de login (slowapi)
│       ├── models.py            Usuario, Registro (histórico), Aviso, Parametros
│       ├── schemas.py           contratos de entrada y salida
│       ├── auth.py              hash PBKDF2 y JWT
│       ├── seed.py              inicialización y datos de demostración
│       ├── escenarios.py        calibración de pesos y umbrales
│       ├── routers/
│       │   ├── autenticacion.py
│       │   ├── admin.py
│       │   └── publico.py
│       └── services/
│           ├── saturacion.py    índice EDWIN extendido + mensajes
│           ├── registros.py
│           └── avisos.py        avisos del personal, independientes de los registros
└── frontend/
    ├── public/
    │   └── logo-san-rafael.png  logo institucional
    ├── package.json
    └── src/
        ├── App.tsx              rutas
        ├── paginas/             TableroPublico, Login, Formulario
        ├── componentes/         BarraSuperior, FaroAlerta, paneles, gráfico, gestión de avisos, iconos
        ├── estilos/global.css   paleta, rejilla 100dvh, faro, formularios
        ├── hooks/               refresco 20 s y animación de cifras
        ├── api/                 cliente HTTP y tipos
        └── utilidades/          formato de fechas y números
```

### Componentes del tablero

| Componente | Rol |
|---|---|
| `BarraSuperior` | Logo, marca, faro, fecha y nota de refresco |
| `FaroAlerta` | Luz de semáforo con cadencia por nivel |
| `PanelEstado` | Gradiente de alerta, frase y arco de saturación |
| `TiraIndicadores` | Personas, médicos, enfermería, camillas (fondo navy) |
| `PanelTriage` | Columnas por nivel de triage |
| `PanelPersonal` / `PanelCamillas` | Detalle del personal y de camillas |
| `GraficoTendencia` | Curva de 24 h (Recharts) |
| `PanelNota` | Mensajes del cálculo + avisos del equipo, en letra grande y rotando si hay varios |
| `GestionAvisos` | Publicar, apagar y borrar avisos (pantalla del personal, independiente del conteo) |
| `PieTablero` | Aviso 123, leyenda de triage, mensaje de gravedad |
| `Iconos` | SVG escritos a mano (sin librería npm extra) |

---

## Un solo proceso (después del piloto)

Cuando el frontend esté compilado, el mismo backend lo sirve. No hace falta reescribir nada:

```powershell
cd frontend
$env:NODE_OPTIONS = '--use-system-ca'
npm run build          # genera frontend/dist

cd ..\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Con `frontend/dist` presente, `http://localhost:8000/` entrega el tablero y el API juntos,
listo para quedar detrás del proxy del hospital. El backend solo sirve archivos que estén
dentro de `dist` (protege contra rutas con `..`).

El script `iniciar-produccion.ps1` (en la raíz del proyecto) hace estos mismos pasos de una
sola vez. Es opcional y no reemplaza a `iniciar-api.ps1` + `iniciar-tablero.ps1`: mientras el
piloto siga operando como hoy, esos dos scripts siguen siendo la forma normal de arrancarlo.

---

## Advertencias del proyecto

- El tablero muestra **solo datos agregados**. Nunca información que identifique a un paciente.
- El aviso de la línea **123** es parte del producto, no un adorno: no se debe quitar.
- Antes de publicarlo en la página del hospital debe revisarlo dirección médica, jurídica y
  comunicaciones.
- Los pesos y umbrales son una propuesta de partida. Hay que calibrarlos con el equipo clínico
  (ver [tablero-urgencias-hsrg-conceptos.md](tablero-urgencias-hsrg-conceptos.md)).
- Cuando se defina el televisor y la distancia de lectura, conviene subir la escala tipográfica
  del CSS para que se lea a 3–5 metros; hoy está calibrado para monitor cercano.

## Documentos relacionados

| Archivo | Contenido |
|---|---|
| [OPERACION.md](OPERACION.md) | Cómo registrar el estado en el turno a turno |
| [tablero-urgencias-hsrg-conceptos.md](tablero-urgencias-hsrg-conceptos.md) | Contexto clínico y decisiones de diseño del índice |
| http://localhost:8000/docs | Contratos del API (con el backend corriendo) |
