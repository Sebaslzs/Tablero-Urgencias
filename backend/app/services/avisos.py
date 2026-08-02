"""Avisos manuales del personal: independientes de los registros numericos.

A diferencia de un Registro, un Aviso no representa un estado de saturacion: es un
anuncio de texto libre ("Llegaron dos ambulancias al tiempo", "Reforzando el turno
de la tarde") que el tablero publico muestra por su cuenta, rotando si hay varios
activos a la vez, sin depender de que alguien vuelva a publicar el conteo de
pacientes o personal.
"""

from datetime import datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models import Aviso
from ..schemas import AvisoActualizar, AvisoCrear

LIMITE_AVISOS_ACTIVOS = 20


def crear_aviso(sesion: Session, datos: AvisoCrear, creado_por: str | None) -> Aviso:
    aviso = Aviso(
        texto=datos.texto.strip(),
        expira_en=datos.expira_en,
        creado_por=creado_por,
    )
    sesion.add(aviso)
    sesion.commit()
    sesion.refresh(aviso)
    return aviso


def listar_avisos(sesion: Session, limite: int = 50) -> list[Aviso]:
    """Todos los avisos recientes (activos e inactivos), para la pantalla de gestion."""
    return list(
        sesion.scalars(select(Aviso).order_by(Aviso.creado_en.desc()).limit(limite))
    )


def avisos_activos(sesion: Session) -> list[Aviso]:
    """Los que se muestran hoy en el tablero publico: activos y sin expirar."""
    ahora = datetime.now()
    consulta = (
        select(Aviso)
        .where(Aviso.activo.is_(True))
        .where(or_(Aviso.expira_en.is_(None), Aviso.expira_en > ahora))
        .order_by(Aviso.creado_en.asc())
        .limit(LIMITE_AVISOS_ACTIVOS)
    )
    return list(sesion.scalars(consulta))


def obtener_aviso(sesion: Session, aviso_id: int) -> Aviso | None:
    return sesion.get(Aviso, aviso_id)


def actualizar_aviso(sesion: Session, aviso: Aviso, cambios: AvisoActualizar) -> Aviso:
    datos = cambios.model_dump(exclude_unset=True)
    if "texto" in datos and datos["texto"] is not None:
        aviso.texto = datos["texto"].strip()
    if "activo" in datos and datos["activo"] is not None:
        aviso.activo = datos["activo"]
    if "expira_en" in datos:
        aviso.expira_en = datos["expira_en"]
    sesion.commit()
    sesion.refresh(aviso)
    return aviso


def eliminar_aviso(sesion: Session, aviso: Aviso) -> None:
    sesion.delete(aviso)
    sesion.commit()
