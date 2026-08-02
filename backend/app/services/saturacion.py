"""Indice de saturacion de urgencias: EDWIN extendido.

Estructura EDWIN para la carga (suma de pacientes ponderada por nivel de triaje,
Res. 5596 de 2015) y, en vez del denominador original Na*(BT-BA), tres razones de
capacidad independientes de las que se toma la peor: el servicio esta tan saturado
como su recurso mas escaso. Asi no hay que inventar equivalencias
medico <-> enfermera <-> auxiliar que nadie ha validado, y el tablero puede decir
cual es el recurso limitante.
"""

from dataclasses import dataclass

PERFIL_EXPONENCIAL = "exponencial"
PERFIL_EDWIN_LINEAL = "edwin_lineal"

# El nivel mas grave pesa mas (nunca usar el numero de triaje "al derecho").
PERFILES_PESOS: dict[str, dict[str, float]] = {
    PERFIL_EXPONENCIAL: {"t1": 32.0, "t2": 16.0, "t3": 4.0, "t4": 2.0, "t5": 1.0},
    PERFIL_EDWIN_LINEAL: {"t1": 5.0, "t2": 4.0, "t3": 3.0, "t4": 2.0, "t5": 1.0},
}

# Capacidad de referencia: carga que cada unidad de recurso absorbe en operacion
# normal. Sin esto el indice no seria comparable con umbrales tipo EDWIN. Valores
# iniciales para un servicio del tamano de HSRG; se recalibran con datos propios.
CARGA_REF_POR_MEDICO = 30.0
CARGA_REF_POR_ENFERMERIA = 15.0
# La referencia por camilla es mas alta que la de personal porque el denominador son
# las camillas *disponibles*, que se reducen justo cuando la carga sube: sin este
# ajuste el termino de camillas dominaria el indice en casi cualquier situacion.
CARGA_REF_POR_CAMILLA = 40.0
PISO_CAMILLAS = 1

UMBRAL_AMARILLA = 1.5
UMBRAL_NARANJA = 2.0
UMBRAL_ROJA = 2.5

ALERTA_VERDE = "verde"
ALERTA_AMARILLA = "amarilla"
ALERTA_NARANJA = "naranja"
ALERTA_ROJA = "roja"

ETIQUETAS_ALERTA: dict[str, str] = {
    ALERTA_VERDE: "Normal",
    ALERTA_AMARILLA: "Alerta temprana",
    ALERTA_NARANJA: "Alta saturación",
    ALERTA_ROJA: "Colapso / riesgo",
}

RECURSO_MEDICOS = "medicos"
RECURSO_ENFERMERIA = "enfermeria"
RECURSO_CAMILLAS = "camillas"

ETIQUETAS_RECURSO: dict[str, str] = {
    RECURSO_MEDICOS: "médicos disponibles",
    RECURSO_ENFERMERIA: "personal de enfermería",
    RECURSO_CAMILLAS: "camillas disponibles",
}

# La etiqueta de arriba es para el formulario del personal; en la pantalla de la sala
# de espera la misma idea se dice en primera persona y sin jerga.
FRASES_RECURSO: dict[str, str] = {
    RECURSO_MEDICOS: "la cantidad de médicos que hay en turno",
    RECURSO_ENFERMERIA: "el personal de enfermería disponible",
    RECURSO_CAMILLAS: "el número de camillas libres que tenemos",
}


@dataclass(frozen=True)
class EntradaOperativa:
    t1: int
    t2: int
    t3: int
    t4: int
    t5: int
    medicos: int
    enfermeras: int
    auxiliares: int
    camillas_totales: int
    camillas_ocupadas: int

    @property
    def pacientes_total(self) -> int:
        return self.t1 + self.t2 + self.t3 + self.t4 + self.t5

    @property
    def enfermeria_total(self) -> int:
        return self.enfermeras + self.auxiliares

    @property
    def camillas_disponibles(self) -> int:
        return max(self.camillas_totales - self.camillas_ocupadas, 0)


@dataclass(frozen=True)
class ParametrosCalculo:
    """Pesos, capacidades de referencia y umbrales, todos configurables."""

    perfil_pesos: str
    pesos: dict[str, float]
    # Carga que cada unidad de recurso absorbe en operacion normal. Con valor 1.0
    # el indice queda en carga/recurso puro; con estos valores 1.0 = capacidad
    # nominal, que es lo que hace comparables los umbrales tipo EDWIN.
    carga_ref_por_medico: float
    carga_ref_por_enfermeria: float
    carga_ref_por_camilla: float
    piso_camillas: int
    umbral_amarilla: float
    umbral_naranja: float
    umbral_roja: float


@dataclass(frozen=True)
class ResultadoSaturacion:
    carga: float
    r_medicos: float
    r_enfermeria: float
    r_camillas: float
    indice: float
    recurso_limitante: str
    ocupacion_pct: float
    alerta: str
    perfil_pesos: str


def parametros_por_defecto(perfil: str = PERFIL_EXPONENCIAL) -> ParametrosCalculo:
    return ParametrosCalculo(
        perfil_pesos=perfil,
        pesos=dict(PERFILES_PESOS[perfil]),
        carga_ref_por_medico=CARGA_REF_POR_MEDICO,
        carga_ref_por_enfermeria=CARGA_REF_POR_ENFERMERIA,
        carga_ref_por_camilla=CARGA_REF_POR_CAMILLA,
        piso_camillas=PISO_CAMILLAS,
        umbral_amarilla=UMBRAL_AMARILLA,
        umbral_naranja=UMBRAL_NARANJA,
        umbral_roja=UMBRAL_ROJA,
    )


def calcular_carga(entrada: EntradaOperativa, pesos: dict[str, float]) -> float:
    return (
        entrada.t1 * pesos["t1"]
        + entrada.t2 * pesos["t2"]
        + entrada.t3 * pesos["t3"]
        + entrada.t4 * pesos["t4"]
        + entrada.t5 * pesos["t5"]
    )


def clasificar_alerta(indice: float, parametros: ParametrosCalculo) -> str:
    if indice >= parametros.umbral_roja:
        return ALERTA_ROJA
    if indice >= parametros.umbral_naranja:
        return ALERTA_NARANJA
    if indice >= parametros.umbral_amarilla:
        return ALERTA_AMARILLA
    return ALERTA_VERDE


def calcular_saturacion(
    entrada: EntradaOperativa, parametros: ParametrosCalculo
) -> ResultadoSaturacion:
    carga = calcular_carga(entrada, parametros.pesos)

    # Piso en cada denominador: al 100% de ocupacion o sin personal registrado el
    # indice tiene que seguir siendo un numero valido, que es justo cuando importa.
    camillas_efectivas = max(entrada.camillas_disponibles, parametros.piso_camillas)

    r_medicos = carga / max(entrada.medicos * parametros.carga_ref_por_medico, 1.0)
    r_enfermeria = carga / max(
        entrada.enfermeria_total * parametros.carga_ref_por_enfermeria, 1.0
    )
    r_camillas = carga / max(camillas_efectivas * parametros.carga_ref_por_camilla, 1.0)

    razones = (
        (r_camillas, RECURSO_CAMILLAS),
        (r_medicos, RECURSO_MEDICOS),
        (r_enfermeria, RECURSO_ENFERMERIA),
    )
    indice, recurso_limitante = max(razones, key=lambda par: par[0])

    ocupacion_pct = (
        entrada.camillas_ocupadas / entrada.camillas_totales * 100
        if entrada.camillas_totales > 0
        else 0.0
    )

    return ResultadoSaturacion(
        carga=round(carga, 2),
        r_medicos=round(r_medicos, 3),
        r_enfermeria=round(r_enfermeria, 3),
        r_camillas=round(r_camillas, 3),
        indice=round(indice, 3),
        recurso_limitante=recurso_limitante,
        ocupacion_pct=round(ocupacion_pct, 1),
        alerta=clasificar_alerta(indice, parametros),
        perfil_pesos=parametros.perfil_pesos,
    )


def explicar_saturacion(
    entrada: EntradaOperativa,
    resultado: ResultadoSaturacion,
    parametros: ParametrosCalculo,
) -> list[str]:
    """El 'por que' para quien espera en la sala: cercano, en primera persona y sin jerga."""
    mensajes: list[str] = []
    criticos = entrada.t1 + entrada.t2

    if entrada.t1 == 1:
        mensajes.append(
            "En este momento estamos atendiendo a una persona cuya vida está en riesgo. "
            "El equipo está concentrado en ella y por eso las demás esperas se alargan."
        )
    elif entrada.t1 > 1:
        mensajes.append(
            f"En este momento estamos atendiendo a {entrada.t1} personas cuya vida está "
            "en riesgo. El equipo está concentrado en ellas y por eso las demás esperas "
            "se alargan."
        )
    elif entrada.t2 == 1:
        mensajes.append(
            "Hay una persona que necesita atención en menos de 30 minutos. Pasa primero, "
            "aunque haya llegado después."
        )
    elif entrada.t2 > 1:
        mensajes.append(
            f"Hay {entrada.t2} personas que necesitan atención en menos de 30 minutos. "
            "Pasan primero, aunque hayan llegado después."
        )

    if entrada.pacientes_total > 0 and criticos == 0:
        carga_t3 = entrada.t3 * parametros.pesos["t3"]
        if resultado.carga > 0 and carga_t3 / resultado.carga >= 0.45:
            mensajes.append(
                f"Hoy la espera viene sobre todo por la cantidad de personas ({entrada.t3}) "
                "con casos urgentes pero estables, no por casos críticos."
            )

    if resultado.alerta != ALERTA_VERDE:
        mensajes.append(
            "Lo que más nos limita en este momento es "
            f"{FRASES_RECURSO[resultado.recurso_limitante]}."
        )

    if entrada.camillas_totales > 0 and entrada.camillas_disponibles == 0:
        mensajes.append(
            "No tenemos camillas libres: estamos esperando a que se desocupe una para "
            "poder recibir a la siguiente persona."
        )

    if resultado.alerta == ALERTA_VERDE:
        mensajes.append(
            "El servicio está trabajando con holgura. Aun así, quien esté más grave pasa "
            "primero: gracias por entenderlo."
        )

    return mensajes
