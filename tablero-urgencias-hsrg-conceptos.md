# Tablero de Urgencias — ESE Hospital San Rafael de Girardota (HSRG)
### Documento de conceptos e ideas en exploración

> Este documento consolida las ideas discutidas al inicio del proyecto. **No es la documentación
> de la aplicación construida.** Para instalar, operar y entender la V1 piloto, ver:
>
> - [README.md](README.md) — documentación técnica completa
> - [OPERACION.md](OPERACION.md) — guía corta para el personal del turno
>
> Nota de alcance del piloto: la V1 se construyó primero para proyectarse **dentro del servicio
> de urgencias**; la publicación en la página web del hospital queda para una fase posterior.

---

## 1. Objetivo del proyecto

El tablero busca cumplir tres propósitos, en este orden de prioridad:

1. **Concientización comunitaria** — que cualquier persona pueda revisar, antes de decidir ir a urgencias, qué tan saturado está el servicio, para decidir con información si su situación amerita ir o puede esperar.
2. **Explicar el "por qué"** — muchas quejas de la comunidad son que "urgencias no atiende", sin saber que el servicio se satura porque un solo paciente crítico (ej. herida de bala, riesgo vital) puede absorber a todo el equipo médico y de enfermería. El tablero debe hacer visible esa razón, no solo un número.
3. **Conocimiento interno** — apoyar a la dirección del hospital con visibilidad del estado del servicio, y a futuro, con analítica histórica para planeación preventiva (no solo correctiva).

**No es** un tablero para publicar en redes sociales ni para reemplazar comunicados oficiales — es un recurso público permanente dentro de la página web del hospital.

---

## 2. Qué mostraría el tablero público

- Personas en urgencias / en espera / en triaje
- Médicos activos
- Camas totales y camas disponibles
- Porcentaje de ocupación (calculado con base en camas disponibles)
- Un **indicador de saturación ponderado por gravedad de triaje** (no un conteo plano), mapeado a las categorías de alerta ya usadas en Colombia: **verde / amarilla / naranja / roja**
- Un mensaje de seguridad siempre visible: *este tablero no aplica para emergencias reales — si hay riesgo vital, acudir de inmediato o llamar a la línea 123, sin importar lo que muestre el tablero*

---

## 3. Diagrama de arquitectura

```mermaid
flowchart TD
    subgraph AUT["Fuentes automáticas"]
        A1["Sistema de historia clínica (HIS)<br/>triaje y flujo de pacientes"]
        A2["Registro de ingresos y altas<br/>→ camas ocupadas (calculado, no digitado)"]
        A3["Biométrico de médicos<br/>documento + hora entrada/salida"]
    end

    subgraph MAN["Fuentes manuales"]
        M1["App de captura manual<br/>médicos activos, camas totales"]
        M2["Tabla de referencia<br/>documento → rol / especialidad"]
    end

    A1 --> P["Proceso de agregación<br/>y ponderación por nivel de triaje"]
    A2 --> P
    A3 --> M2
    M2 --> P
    M1 --> P

    P --> E1["Estado actual agregado<br/>(sin datos de pacientes individuales)"]
    P --> E2["Tabla histórica<br/>snapshot + fecha/hora, se acumula, no se sobreescribe"]

    E1 --> S1["Página pública<br/>refresco cada 5–10 min"]
    E2 --> S2["Analítica interna<br/>tendencias y planeación preventiva"]

    A1 --> I1["Tablero interno de dirección<br/>Power BI, refresco normal (pocas veces al día)"]
```

**Idea clave de esta arquitectura:** la pieza pública y la pieza interna son dos productos separados, con distinta frecuencia de actualización y distinto nivel de detalle. Lo público nunca toca datos identificables; lo interno puede tener el detalle clínico que el hospital ya maneja normalmente.

---

## 4. Fuentes de datos: qué es automático y qué es manual

| Dato | Origen propuesto | Notas |
|---|---|---|
| Triaje por nivel, flujo de pacientes (esperando, en atención) | **Automático** | Toda IPS está obligada a registrar el triaje de cada paciente (Res. 5596 de 2015) — casi seguro ya existe en el sistema que usa urgencias hoy |
| Camas ocupadas | **Automático (calculado)** | Si el sistema registra ingreso/alta, se calcula (ingreso activo sin alta = ocupada) en vez de que alguien lo cuente a mano |
| Camas totales (capacidad instalada) | Semi-manual | Cambia rara vez (remodelación, ampliación) — no necesita actualizarse cada turno |
| Médicos activos | Manual, o semi-automático | El biométrico de entrada da documento + hora, pero no rol — se complementa con una tabla pequeña documento → rol, mantenida aparte |
| Ocupación de camillas | Manual por ahora | Se exploró visión artificial (cámaras); ver sección 6 antes de invertir ahí — sensores de presión, PIR, o un botón físico son alternativas más simples y baratas para la misma señal |

**Primer paso concreto:** confirmar con sistemas/TI qué tan accesible es la base de datos del software que usa urgencias hoy (consulta directa, reporte programable, o nada — y entonces también manual).

---

## 5. Sistema de puntos por triaje

Idea central: que un caso muy grave pueda saturar casi automáticamente el indicador, porque en la realidad eso es lo que pasa con el personal disponible.

| Nivel (Res. 5596 de 2015) | Descripción | Peso relativo propuesto |
|---|---|---|
| Triage I | Riesgo vital, requiere maniobras de reanimación inmediatas | Muy alto — pensado para que 1–2 casos activos ya empujen el indicador a "saturado" |
| Triage II | Riesgo de deterioro rápido o muerte, atención en ≤30 min | Alto |
| Triage III | Urgente | Medio |
| Triage IV | Menos urgente | Bajo |
| Triage V | No urgente | Mínimo |

La suma ponderada se compara contra una capacidad normal de referencia (personal en turno, camas habilitadas) y se traduce a una de las cuatro alertas:

| Alerta | Color | Referencia ilustrativa |
|---|---|---|
| Normal | Verde | Por debajo del umbral base |
| Alerta temprana | Amarilla | P. ej. Bogotá activa la amarilla sobre 90% de ocupación y la desactiva bajando de 85% |
| Alta saturación | Naranja | Umbral intermedio — a definir con el hospital |
| Colapso / riesgo | Roja | Umbral crítico — coordinación con CRUE Antioquia |

*Los pesos exactos y los umbrales los debe validar el equipo clínico — esto es un punto de partida, no una definición médica.*

Esta lógica sigue el mismo principio de escalas ya validadas como NEDOCS: pesar lo que consume más recursos, no solo contar personas.

---

## 6. Ideas exploradas para automatizar más — con matices

- **Cámaras de visión artificial** (detectar camilla ocupada por presencia en zona delimitada >1 min): la idea funciona en concepto, pero implica tres cosas a considerar antes de invertir ahí: (1) costo y alcance — es un proyecto de infraestructura aparte, con presupuesto y compras propias; (2) categoría de riesgo distinta — cámaras en zona de atención clínica necesitan revisión jurídica y de comité de ética, más allá de lo que ya se habló sobre los datos; (3) la detección en sí no es trivial (falsos positivos por personal, familiares, equipo movido) y requeriría un piloto real. Alternativa más simple y barata para la misma señal: sensores de presión, sensores PIR, o un botón físico.
- **Biométrico de médicos**: buena idea y viable — el equipo casi seguro permite exportar o consultar el registro de entradas/salidas por documento. Se complementa con una tabla pequeña documento → rol, que es el mismo tipo de modelo dimensional (tabla de hechos + dimensión) que ya se usa en los otros tableros de HSRG.

---

## 7. Por qué no depender solo del refresco nativo de Power BI (para la pieza pública)

- Power BI Pro permite máximo 8 refrescos programados al día por dataset (~cada 3 horas) — insuficiente para algo que alguien revisa justo antes de decidir si ir a urgencias.
- Para la pieza pública: un proceso pequeño (script en Python, o un flujo de Power Automate) cada 5–10 minutos que combine fuentes automáticas + manuales, calcule el puntaje ponderado, y actualice una tabla o archivo pequeño ya agregado — ese es el único punto de salida hacia afuera.
- Una página web sencilla (HTML/JS) lee ese archivo y se refresca sola. Es un proyecto de días, no de meses.
- El tablero interno de dirección puede seguir viviendo en Power BI normal, sin cambios.
- Para la app de captura manual del personal, Power Apps es la ruta de menor fricción (mismo ecosistema que Power BI, se conecta directo a Excel/SharePoint/Dataverse).
- Pregunta abierta: ¿alguien del equipo o de sistemas ya ha escrito código más allá de Power Query/DAX (Python, JavaScript)? Eso decide si la pieza pública se construye directamente o si conviene apoyo de TI para esa parte puntual.

---

## 8. Componente de analítica histórica y preventiva (a futuro)

**Decisión que hay que tomar desde el inicio, porque después no se puede reconstruir:** el backend no debe solo sobreescribir el "estado actual" — debe ir **apilando cada snapshot con fecha y hora** en una tabla histórica aparte. Sin esto, en un año no habrá nada que analizar.

Para que esa historia sirva para identificar patrones (fechas del año con más gente, por qué razón, en qué horarios) conviene capturar además:

- **Motivo de consulta / diagnóstico** (código CIE-10), no solo el nivel de triaje — probablemente ya existe en el sistema porque toda IPS lo reporta para RIPS. Permite cruzar gravedad con causa.
- **Una dimensión de calendario** (festivos, fines de semana, temporada, eventos locales) — mismo patrón de tabla de fechas que ya se usa en los otros modelos en estrella de HSRG.

Ejemplo real de por qué esto vale la pena: el Instituto Nacional de Salud reporta consistentemente a Antioquia entre los departamentos con más lesionados por pólvora cada diciembre — un patrón anual, conocido, predecible. Tener esa historia propia permite reforzar personal e insumos *antes* de esas fechas, en vez de reaccionar cuando ya está saturado.

La capa histórica detallada (con diagnóstico, franja horaria, etc.) se queda **interna** — el tablero público sigue mostrando solo agregados. No es un riesgo nuevo: es el mismo tipo de dato clínico que el hospital ya maneja para RIPS y estadísticas.

---

## 9. Privacidad y gobernanza

- Triaje y cualquier dato clínico, siempre **agregado**, nunca a nivel individual o identificable — más relevante en una ciudad como Girardota que en una gran metrópoli.
- El mensaje de seguridad (sección 2) es tan importante como el dato mismo.
- Al ser un canal público a nombre del hospital (no un tablero interno), antes de publicarlo debería revisarlo dirección médica, jurídica y comunicaciones — y considerar un piloto limitado antes de la versión 100% pública.
- El tablero no resuelve la saturación, solo la hace visible — sigue siendo útil, pero no reemplaza atacar la causa de fondo (capacidad, personal, flujo de pacientes).

---

## 10. Referencias externas revisadas

- **Canadá** — St. Mary's General (Kitchener, Ontario): reloj de espera en tiempo real desde 2012, ~90% de precisión. Vancouver: tablero público de 5 hospitales, actualizado cada 5 minutos, con mensaje explícito de que no aplica para dolor de pecho ni emergencias reales.
- **Colombia** — CRUE Antioquia (Secretaría Seccional de Salud y Protección Social de Antioquia, bajo Resolución 1220 de 2010) coordina disponibilidad de camas a nivel departamental. CRUE Santander publica capacidad instalada en tiempo real por institución — patrón similar al que se plantea acá.
- **Alertas verde/amarilla/naranja/roja** — sistema ya estandarizado en Colombia para ocupación hospitalaria (ejemplo: Bogotá activa la amarilla sobre 90% de ocupación).
- **Estados Unidos** — varios hospitales publican tiempos de espera casi como estrategia de mercadeo; hay evidencia de que hasta 60% de los pacientes elegiría el hospital con la espera más corta, lo que puede pesar más que la urgencia real del caso.
- **Estudio en un hospital colombiano** — el personal subestimó qué tan saturada estaba la urgencia en el 87% de las evaluaciones hechas en los momentos de mayor saturación real — apoya usar un cálculo objetivo en vez de depender solo de percepción manual.
- **NEDOCS** — escala validada para estimar severidad de hacinamiento en urgencias, referencia para la lógica de ponderación.
- **Resolución 5596 de 2015** — define las 5 categorías obligatorias de triaje en Colombia.

---

## 11. Próximos pasos sugeridos

- [ ] Confirmar con sistemas/TI qué acceso hay a la base de datos del software de urgencias (consulta directa, reporte programable, o ninguna)
- [ ] Confirmar si HSRG ya reporta capacidad instalada al CRUE Antioquia, y bajo qué categorías
- [ ] Confirmar capacidad de programación del equipo más allá de Power Query/DAX (Python, JavaScript)
- [ ] Validar con el equipo clínico los pesos del sistema de puntos por triaje y los umbrales de alerta
- [ ] Definir con dirección médica, jurídica y comunicaciones el proceso de revisión antes de publicar
