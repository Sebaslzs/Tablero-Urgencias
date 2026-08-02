"""Endpoints abiertos del tablero. Solo agregados: nunca datos de pacientes."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db import obtener_sesion
from ..schemas import AvisoPublico, EstadoPublico, PuntoSerie, Umbrales
from ..services import avisos as avisos_repo
from ..services import registros as repo
from ..services import saturacion

router = APIRouter(prefix="/api/publico", tags=["publico"])

MINUTOS_PARA_DESACTUALIZADO = 90


@router.get("/estado", response_model=EstadoPublico)
def estado(sesion: Session = Depends(obtener_sesion)) -> EstadoPublico:
    registro = repo.ultimo_registro(sesion)
    if registro is None:
        return EstadoPublico(disponible=False)

    parametros = repo.obtener_parametros(sesion).a_parametros_calculo()
    entrada = repo.entrada_de_registro(registro)
    resultado = saturacion.ResultadoSaturacion(
        carga=registro.carga,
        r_medicos=registro.r_medicos,
        r_enfermeria=registro.r_enfermeria,
        r_camillas=registro.r_camillas,
        indice=registro.indice,
        recurso_limitante=registro.recurso_limitante,
        ocupacion_pct=registro.ocupacion_pct,
        alerta=registro.alerta,
        perfil_pesos=registro.perfil_pesos,
    )

    antiguedad = int((datetime.now() - registro.fecha_hora).total_seconds() // 60)

    return EstadoPublico(
        disponible=True,
        fecha_hora=registro.fecha_hora,
        antiguedad_minutos=max(antiguedad, 0),
        dato_desactualizado=antiguedad > MINUTOS_PARA_DESACTUALIZADO,
        pacientes_total=entrada.pacientes_total,
        triage={
            "I": registro.t1,
            "II": registro.t2,
            "III": registro.t3,
            "IV": registro.t4,
            "V": registro.t5,
        },
        medicos=registro.medicos,
        enfermeras=registro.enfermeras,
        auxiliares=registro.auxiliares,
        camillas_totales=registro.camillas_totales,
        camillas_ocupadas=registro.camillas_ocupadas,
        camillas_disponibles=entrada.camillas_disponibles,
        ocupacion_pct=registro.ocupacion_pct,
        indice=registro.indice,
        alerta=registro.alerta,
        alerta_etiqueta=saturacion.ETIQUETAS_ALERTA.get(registro.alerta, "Normal"),
        recurso_limitante=registro.recurso_limitante,
        recurso_limitante_etiqueta=saturacion.ETIQUETAS_RECURSO.get(
            registro.recurso_limitante, ""
        ),
        umbrales=Umbrales(
            amarilla=parametros.umbral_amarilla,
            naranja=parametros.umbral_naranja,
            roja=parametros.umbral_roja,
        ),
        mensajes=saturacion.explicar_saturacion(entrada, resultado, parametros),
        notas=registro.notas,
    )


@router.get("/avisos", response_model=list[AvisoPublico])
def avisos_publicos(sesion: Session = Depends(obtener_sesion)) -> list[AvisoPublico]:
    """Avisos activos para rotar en el tablero. Sin autoria ni datos administrativos."""
    return [AvisoPublico.model_validate(a) for a in avisos_repo.avisos_activos(sesion)]


@router.get("/serie", response_model=list[PuntoSerie])
def serie(
    horas: int = Query(24, ge=1, le=168),
    sesion: Session = Depends(obtener_sesion),
) -> list[PuntoSerie]:
    return [
        PuntoSerie(
            fecha_hora=registro.fecha_hora,
            indice=registro.indice,
            alerta=registro.alerta,
            pacientes_total=registro.t1 + registro.t2 + registro.t3 + registro.t4 + registro.t5,
            ocupacion_pct=registro.ocupacion_pct,
        )
        for registro in repo.serie(sesion, horas)
    ]
