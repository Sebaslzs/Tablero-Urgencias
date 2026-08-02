from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..auth import usuario_actual
from ..db import obtener_sesion
from ..schemas import (
    AvisoActualizar,
    AvisoCrear,
    AvisoRespuesta,
    CalculoPrevio,
    ParametrosActualizar,
    ParametrosRespuesta,
    RegistroCrear,
    RegistroRespuesta,
    UsuarioActual,
)
from ..services import avisos as avisos_repo
from ..services import registros as repo
from ..services import saturacion

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/registros", response_model=RegistroRespuesta, status_code=201)
def crear_registro(
    datos: RegistroCrear,
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> RegistroRespuesta:
    registro = repo.crear_registro(sesion, datos, registrado_por=actual.usuario)
    return RegistroRespuesta.model_validate(registro)


@router.get("/registros", response_model=list[RegistroRespuesta])
def listar_registros(
    limite: int = Query(20, ge=1, le=200),
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> list[RegistroRespuesta]:
    return [
        RegistroRespuesta.model_validate(registro)
        for registro in repo.registros_recientes(sesion, limite)
    ]


@router.get("/ultimo", response_model=RegistroRespuesta | None)
def ultimo(
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> RegistroRespuesta | None:
    registro = repo.ultimo_registro(sesion)
    return RegistroRespuesta.model_validate(registro) if registro else None


@router.post("/previsualizar", response_model=CalculoPrevio)
def previsualizar(
    datos: RegistroCrear,
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> CalculoPrevio:
    """Calcula sin guardar, para que el jefe vea el efecto antes de publicar."""
    parametros = repo.obtener_parametros(sesion).a_parametros_calculo()
    resultado = saturacion.calcular_saturacion(repo.a_entrada(datos), parametros)
    return CalculoPrevio(
        carga=resultado.carga,
        indice=resultado.indice,
        r_medicos=resultado.r_medicos,
        r_enfermeria=resultado.r_enfermeria,
        r_camillas=resultado.r_camillas,
        recurso_limitante=resultado.recurso_limitante,
        recurso_limitante_etiqueta=saturacion.ETIQUETAS_RECURSO[resultado.recurso_limitante],
        ocupacion_pct=resultado.ocupacion_pct,
        alerta=resultado.alerta,
        alerta_etiqueta=saturacion.ETIQUETAS_ALERTA[resultado.alerta],
    )


@router.get("/parametros", response_model=ParametrosRespuesta)
def leer_parametros(
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> ParametrosRespuesta:
    return ParametrosRespuesta.model_validate(repo.obtener_parametros(sesion))


@router.put("/parametros", response_model=ParametrosRespuesta)
def actualizar_parametros(
    cambios: ParametrosActualizar,
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> ParametrosRespuesta:
    parametros = repo.obtener_parametros(sesion)
    for campo, valor in cambios.model_dump(exclude_none=True).items():
        setattr(parametros, campo, valor)
    parametros.actualizado_en = datetime.now()
    sesion.commit()
    sesion.refresh(parametros)
    return ParametrosRespuesta.model_validate(parametros)


def _obtener_aviso_o_404(sesion: Session, aviso_id: int):
    aviso = avisos_repo.obtener_aviso(sesion, aviso_id)
    if aviso is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aviso no encontrado")
    return aviso


@router.post("/avisos", response_model=AvisoRespuesta, status_code=201)
def crear_aviso(
    datos: AvisoCrear,
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> AvisoRespuesta:
    aviso = avisos_repo.crear_aviso(sesion, datos, creado_por=actual.usuario)
    return AvisoRespuesta.model_validate(aviso)


@router.get("/avisos", response_model=list[AvisoRespuesta])
def listar_avisos(
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> list[AvisoRespuesta]:
    return [AvisoRespuesta.model_validate(a) for a in avisos_repo.listar_avisos(sesion)]


@router.patch("/avisos/{aviso_id}", response_model=AvisoRespuesta)
def actualizar_aviso(
    aviso_id: int,
    cambios: AvisoActualizar,
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> AvisoRespuesta:
    aviso = _obtener_aviso_o_404(sesion, aviso_id)
    aviso = avisos_repo.actualizar_aviso(sesion, aviso, cambios)
    return AvisoRespuesta.model_validate(aviso)


@router.delete("/avisos/{aviso_id}", status_code=204)
def eliminar_aviso(
    aviso_id: int,
    sesion: Session = Depends(obtener_sesion),
    actual: UsuarioActual = Depends(usuario_actual),
) -> None:
    aviso = _obtener_aviso_o_404(sesion, aviso_id)
    avisos_repo.eliminar_aviso(sesion, aviso)
