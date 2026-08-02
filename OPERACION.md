# Guía de operación — Tablero de Urgencias

Documento corto para el personal que registra el estado del servicio. La documentación
técnica completa está en [README.md](README.md).

## Antes de empezar el turno

1. Confirmar que el PC del piloto está encendido y que las dos ventanas de PowerShell siguen
   abiertas (`iniciar-api.ps1` e `iniciar-tablero.ps1`). Si no:
   - Abrir PowerShell en la carpeta del proyecto.
   - Ejecutar `.\iniciar-api.ps1` y dejarla abierta.
   - En otra ventana, ejecutar `.\iniciar-tablero.ps1` y dejarla abierta.
2. En el televisor o monitor del área, abrir el navegador en
   **http://localhost:5173/** (o la IP del PC si se abre desde otro equipo) y pulsar **F11**
   para pantalla completa.
3. El tablero se actualiza solo cada 20 segundos. No hace falta recargarlo a mano.

## Cómo publicar el estado

1. En un PC o tablet del área (no en la pantalla pública), abrir:
   **http://localhost:5173/admin/login**
2. Entrar con el usuario autorizado (el del piloto por defecto es `jefe.urgencias`; la clave
   la define quien administra el sistema).
3. Revisar o corregir:
   - **Pacientes por triage** (I a V): contar quién está en el servicio *en este momento*.
   - **Personal**: médicos, enfermería profesional y auxiliares disponibles para urgencias.
   - **Camillas**: totales y ocupadas.
4. Mirar la vista previa al pie: color de alerta e índice. Si no cuadra con lo que se siente
   en el servicio, revisar los conteos antes de publicar.
5. Pulsar **Publicar en el tablero**. En menos de 20 segundos la pantalla pública lo muestra.

Los avisos para la comunidad (ver más abajo) son independientes de estos pasos: se publican
aparte, sin necesidad de volver a contar pacientes o personal.

Cada publicación **agrega** un registro; no borra el anterior. Así queda el histórico del día.

## Cada cuánto registrar

Recomendación del piloto:

| Situación | Frecuencia sugerida |
|---|---|
| Turno normal | Cada 30–60 minutos |
| Cambio de turno | Al inicio, con el personal del turno nuevo |
| Pico o caso crítico | En cuanto cambie de forma notable el servicio |
| Noche muy tranquila | Puede espaciarse; no dejar pasar más de ~90 minutos |

Si el dato lleva más de hora y media, el tablero avisa que está desactualizado.

## Qué significa cada color

| Color | Nombre | Qué transmitir a quien espera |
|---|---|---|
| Verde | Normal | El equipo atiende con normalidad |
| Amarillo | Alerta temprana | Hay más gente de lo habitual; la espera puede alargarse |
| Naranja | Alta saturación | Servicio muy lleno; casos leves conviene esperar o usar consulta prioritaria |
| Rojo | Colapso / riesgo | Varias urgencias graves a la vez; la espera será larga si no hay riesgo vital |

La atención **siempre** va por gravedad (triage), no por orden de llegada. Eso no cambia con
el color.

## Los avisos para la comunidad

Sirven para explicar algo que el número no dice. Viven en su propia sección dentro de
`/admin/registro` ("Avisos para la pantalla pública"), separada del formulario de conteo: se
publican y se apagan sin tocar las cifras de pacientes o personal.

Ejemplos útiles:

- “Llegaron dos ambulancias al tiempo; el equipo está atendiendo esos casos.”
- “Estamos reforzando el turno; en unos minutos mejorará la espera.”

No escribir: nombres, historias clínicas, diagnósticos, placas, ni nada que permita
identificar a una persona.

Un aviso queda visible hasta que alguien lo apague o lo borre desde esa misma sección — no
desaparece solo. Si hay más de un aviso activo a la vez, el tablero los muestra por turnos, unos
segundos cada uno, así que no hace falta elegir solo uno: se pueden dejar varios activos si hay
varias cosas que comunicar.

## Si algo falla

| Síntoma | Qué hacer |
|---|---|
| El tablero dice “Todavía no hay información publicada” | Publicar al menos un registro desde el formulario |
| El formulario no deja entrar | Confirmar usuario y clave; si la sesión expiró, volver a `/admin/login` |
| El tablero no cambia tras publicar | Esperar hasta 20 s; si sigue igual, recargar la página del tablero (F5) |
| La página no carga | Revisar que las dos ventanas de PowerShell sigan abiertas y sin errores en rojo |
| Puerto 8000 ocupado | Cerrar la ventana vieja del API o reiniciar `.\iniciar-api.ps1` |

Si el PC se reinició, volver a ejecutar los dos scripts de la sección “Antes de empezar”.

## Privacidad

- En la pantalla pública solo salen **números agregados** y, si se escribió, una nota general.
- Nunca digitar en el formulario datos que identifiquen a un paciente.
- El enlace de administración no aparece en el tablero a propósito: no compartirlo en la sala
  de espera.

## Contacto técnico del piloto

Quien mantenga el PC del área (instalación, claves, calibración de umbrales) es la persona de
referencia cuando el sistema no arranca o hay que cambiar pesos y umbrales. Los detalles
técnicos están en el [README.md](README.md).
