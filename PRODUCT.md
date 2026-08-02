# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

1. **Comunidad / público en general** — personas antes de decidir si ir a urgencias, o ya esperando en la sala. Su tarea: entender rápido qué tan saturado está el servicio y por qué, en un tono tranquilizador y no técnico.
2. **Personal de turno de urgencias** (jefe de turno y quien registre en su nombre) — captura los conteos de triage, personal y camillas, y publica avisos para la comunidad, sin tener que repetir lo que casi no cambia entre publicaciones.
3. **Dirección del hospital** (dirección médica / gerencia) — visibilidad del estado del servicio hoy, y a futuro, analítica histórica para planeación preventiva, no solo correctiva. (Confirmado como usuario primario actual, no solo futuro.)

## Product Purpose

Mostrar en tiempo real qué tan saturado está el servicio de urgencias, en este orden de prioridad: (1) concientización comunitaria antes de decidir si ir a urgencias; (2) explicar el "por qué" — un solo paciente crítico (triage I) puede absorber casi todo el equipo médico y de enfermería, y el tablero debe hacer visible esa razón, no solo un número; (3) conocimiento interno para dirección del hospital. El índice se calcula ponderando la carga por nivel de triage contra la peor de tres razones de capacidad (médicos, enfermería, camillas) — nunca un conteo plano. No reemplaza comunicados oficiales ni aplica para emergencias reales; el aviso de la línea 123 siempre acompaña el dato.

## Positioning

Índice de saturación ponderado por triage al estilo NEDOCS/EDWIN (categorías de la Res. 5596 de 2015), donde el recurso limitante se nombra explícitamente (cuál de médicos/enfermería/camillas es el cuello de botella) en vez de un porcentaje de ocupación opaco. Un producto vecino que solo cuente pacientes o mida ocupación de camas no podría replicar honestamente este mecanismo de "la peor de tres razones, nombrando el cuello de botella" ni la ponderación exponencial que permite que un solo paciente en triage I sature la lectura.

## Operating Context

- Hoy corre como pantalla proyectada dentro del propio servicio de urgencias (sala de espera o área visible), todavía no en la web pública del hospital.
- El personal publica desde `/admin/registro` en un PC o tablet del área; el tablero público es una pantalla separada, sin autenticación, que se refresca sola cada 20 s, pensada para pantalla completa (F11) en un televisor o monitor del servicio — hoy calibrada para monitor cercano, no todavía para lectura a 3–5 m.
- Cada publicación es aditiva: se apila un registro nuevo, nunca se sobrescribe el anterior.
- Los avisos para la comunidad son independientes del registro numérico: se publican y se apagan sin volver a contar pacientes o personal.
- Futuro planeado (no construido): publicación como iframe en hospitalgirardota.gov.co (WordPress, dominio .gov.co) vía un servicio relay de solo-empuje-hacia-afuera, condicionado a revisión de dirección médica, jurídica y comunicaciones, y al cierre previo de brechas de seguridad conocidas.

## Capabilities and Constraints

- El tablero público muestra solo datos agregados — nunca información que identifique a un paciente. Es una restricción de privacidad dura, no una decisión de estilo.
- El aviso de la línea 123 es un requisito permanente del producto, no un adorno — no debe quitarse.
- Pesos de saturación, cargas de referencia y umbrales de alerta son configurables en caliente (`PUT /api/admin/parametros`) y son un punto de partida de calibración clínica, no umbrales médicos definitivos — deben poder seguir ajustándose sin tocar código.
- Restricciones técnicas conocidas antes de exponerse a internet (auditoría interna, 2026-08-01): secretos por defecto en configuración, sin límite de intentos de login verificado en arranque, frontend servido con el servidor de desarrollo de Vite en vez de build de producción, y sin pruebas automatizadas del cálculo de saturación. Son prerrequisitos documentados en PLAN-WEB-Y-AVISOS.md antes de cualquier exposición a internet, todavía sin resolver.
- No incluido todavía: integración con historia clínica (HIS), biométrico de personal, sensores, reporte al CRUE, publicación en la web institucional, analítica histórica con CIE-10.
- Por debajo de 1024 px de ancho el tablero público pasa a una sola columna con desplazamiento — esa vista angosta es la que usará la comunidad desde el teléfono una vez publicado en la web del hospital.

## Brand Commitments

- Nombre institucional: ESE Hospital San Rafael de Girardota (HSRG).
- Logo institucional: `frontend/public/logo-san-rafael.png`, usado en encabezado, acceso y favicon.
- Voz: primera persona, tono cercano y tranquilizador en el tablero público ("estamos atendiendo…", "gracias por su paciencia") — escrito para quien espera, no como informe técnico.
- Restricción visual vinculante indicada por el usuario: la paleta del tablero público debe seguir apoyándose en los colores del logo institucional como paleta dominante, y la tipografía debe moverse hacia algo más profesional. (Se registra como restricción; el sistema completo de paleta y tipografía es una decisión de mundo visual para trabajo de diseño posterior, no se desarrolla aquí.)

## Evidence on Hand

- Activos reales: solo el archivo del logo institucional. Los datos de demostración vienen de `backend/app/seed.py --demo` (24 h de ejemplo), no son historial operativo real.
- Ausencia explícita confirmada: no existe todavía guía de marca, paleta de color oficial más allá del logo, testimonios, casos de estudio ni prensa — trabajo de diseño futuro no debe inventarlos.
- Referencias externas ya investigadas (ver `tablero-urgencias-hsrg-conceptos.md`): reloj de espera en tiempo real de St. Mary's General (Kitchener), tablero público de 5 hospitales de Vancouver, coordinación de camas de CRUE Antioquia / CRUE Santander, convención colombiana de alertas verde/amarilla/naranja/roja por ocupación hospitalaria, escala NEDOCS de hacinamiento.

## Product Principles

1. Explicar el "por qué", no solo un número — un solo paciente crítico (triage I) puede saturar todo el equipo; el tablero debe hacerlo visible, no esconderlo detrás de un conteo plano.
2. Nunca exponer datos de paciente identificables en el tablero público — la agregación es un límite duro, no una opción de interfaz.
3. El tablero público debe seguir funcionando aunque cualquier futura integración o relay externo falle — la pantalla interna es la base innegociable.
4. Registros numéricos y avisos son canales independientes — publicar uno nunca debe exigir volver a llenar o reiniciar el otro.
5. La atención siempre va por gravedad de triage, nunca por orden de llegada ni por el color del tablero — el tablero explica la urgencia, nunca reemplaza el triage clínico.

## Accessibility & Inclusion

Estándar objetivo para cuando se publique en hospitalgirardota.gov.co: WCAG 2.1 AA, alineado con la Resolución 1519 de 2020 para sitios .gov.co en Colombia (confirmado por el usuario como meta para ese trabajo futuro). El piloto actual ya implementa `role="status"`/`aria-live` en el faro de alerta, nombra siempre el nivel de alerta en texto (no solo color o parpadeo), y respeta `prefers-reduced-motion`.
