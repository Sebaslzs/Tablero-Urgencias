"""Operaciones sobre parametros y registros compartidas por los routers."""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Parametros, Registro
from ..schemas import RegistroCrear
from . import saturacion


def obtener_parametros(sesion: Session) -> Parametros:
    parametros = sesion.get(Parametros, 1)
    if parametros is None:
        parametros = Parametros(id=1)
        sesion.add(parametros)
        sesion.commit()
    return parametros


def a_entrada(datos: RegistroCrear) -> saturacion.EntradaOperativa:
    return saturacion.EntradaOperativa(
        t1=datos.t1,
        t2=datos.t2,
        t3=datos.t3,
        t4=datos.t4,
        t5=datos.t5,
        medicos=datos.medicos,
        enfermeras=datos.enfermeras,
        auxiliares=datos.auxiliares,
        camillas_totales=datos.camillas_totales,
        camillas_ocupadas=datos.camillas_ocupadas,
    )


def entrada_de_registro(registro: Registro) -> saturacion.EntradaOperativa:
    return saturacion.EntradaOperativa(
        t1=registro.t1,
        t2=registro.t2,
        t3=registro.t3,
        t4=registro.t4,
        t5=registro.t5,
        medicos=registro.medicos,
        enfermeras=registro.enfermeras,
        auxiliares=registro.auxiliares,
        camillas_totales=registro.camillas_totales,
        camillas_ocupadas=registro.camillas_ocupadas,
    )


def crear_registro(
    sesion: Session, datos: RegistroCrear, registrado_por: str | None
) -> Registro:
    parametros = obtener_parametros(sesion).a_parametros_calculo()
    entrada = a_entrada(datos)
    resultado = saturacion.calcular_saturacion(entrada, parametros)

    registro = Registro(
        fecha_hora=datos.fecha_hora or datetime.now(),
        t1=datos.t1,
        t2=datos.t2,
        t3=datos.t3,
        t4=datos.t4,
        t5=datos.t5,
        medicos=datos.medicos,
        enfermeras=datos.enfermeras,
        auxiliares=datos.auxiliares,
        camillas_totales=datos.camillas_totales,
        camillas_ocupadas=datos.camillas_ocupadas,
        notas=(datos.notas or None),
        carga=resultado.carga,
        indice=resultado.indice,
        r_medicos=resultado.r_medicos,
        r_enfermeria=resultado.r_enfermeria,
        r_camillas=resultado.r_camillas,
        recurso_limitante=resultado.recurso_limitante,
        ocupacion_pct=resultado.ocupacion_pct,
        alerta=resultado.alerta,
        perfil_pesos=resultado.perfil_pesos,
        registrado_por=registrado_por,
    )
    sesion.add(registro)
    sesion.commit()
    sesion.refresh(registro)
    return registro


def ultimo_registro(sesion: Session) -> Registro | None:
    return sesion.scalar(select(Registro).order_by(Registro.fecha_hora.desc()).limit(1))


def registros_recientes(sesion: Session, limite: int = 20) -> list[Registro]:
    return list(
        sesion.scalars(select(Registro).order_by(Registro.fecha_hora.desc()).limit(limite))
    )


def serie(sesion: Session, horas: int = 24) -> list[Registro]:
    desde = datetime.now() - timedelta(hours=horas)
    return list(
        sesion.scalars(
            select(Registro)
            .where(Registro.fecha_hora >= desde)
            .order_by(Registro.fecha_hora.asc())
        )
    )
