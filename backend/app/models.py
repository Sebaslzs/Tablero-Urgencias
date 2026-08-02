"""Modelos SQLite.

Las fechas se guardan en hora local del hospital (naive) porque el piloto es de un
solo sitio y el tablero muestra siempre "hora de Girardota".
"""

from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base
from .services import saturacion

PESOS_INICIALES = saturacion.PERFILES_PESOS[saturacion.PERFIL_EXPONENCIAL]


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    clave_hash: Mapped[str] = mapped_column(String(255))
    nombre: Mapped[str] = mapped_column(String(120))
    activo: Mapped[bool] = mapped_column(default=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Registro(Base):
    """Snapshot del servicio. Cada guardado apila una fila: no se sobreescribe."""

    __tablename__ = "registros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.now)

    t1: Mapped[int] = mapped_column(Integer, default=0)
    t2: Mapped[int] = mapped_column(Integer, default=0)
    t3: Mapped[int] = mapped_column(Integer, default=0)
    t4: Mapped[int] = mapped_column(Integer, default=0)
    t5: Mapped[int] = mapped_column(Integer, default=0)

    medicos: Mapped[int] = mapped_column(Integer, default=0)
    enfermeras: Mapped[int] = mapped_column(Integer, default=0)
    auxiliares: Mapped[int] = mapped_column(Integer, default=0)

    camillas_totales: Mapped[int] = mapped_column(Integer, default=0)
    camillas_ocupadas: Mapped[int] = mapped_column(Integer, default=0)

    notas: Mapped[str | None] = mapped_column(Text, nullable=True)

    carga: Mapped[float] = mapped_column(Float, default=0.0)
    indice: Mapped[float] = mapped_column(Float, default=0.0)
    r_medicos: Mapped[float] = mapped_column(Float, default=0.0)
    r_enfermeria: Mapped[float] = mapped_column(Float, default=0.0)
    r_camillas: Mapped[float] = mapped_column(Float, default=0.0)
    recurso_limitante: Mapped[str] = mapped_column(String(20), default=saturacion.RECURSO_MEDICOS)
    ocupacion_pct: Mapped[float] = mapped_column(Float, default=0.0)
    alerta: Mapped[str] = mapped_column(String(20), default=saturacion.ALERTA_VERDE)
    perfil_pesos: Mapped[str] = mapped_column(String(30), default=saturacion.PERFIL_EXPONENCIAL)

    registrado_por: Mapped[str | None] = mapped_column(String(60), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Aviso(Base):
    """Anuncio manual del personal, independiente de los registros numericos.

    Antes la unica forma de avisar algo era el campo 'notas' de un Registro, que se
    borraba cada vez que se publicaba un nuevo conteo sin volver a escribirla. Un
    Aviso vive por su cuenta: se crea, se apaga o se borra sin tocar la saturacion.
    """

    __tablename__ = "avisos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    texto: Mapped[str] = mapped_column(String(280))
    activo: Mapped[bool] = mapped_column(default=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.now)
    creado_por: Mapped[str | None] = mapped_column(String(60), nullable=True)
    expira_en: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Parametros(Base):
    """Fila unica de configuracion: pesos, capacidades de referencia y umbrales."""

    __tablename__ = "parametros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)

    perfil_pesos: Mapped[str] = mapped_column(String(30), default=saturacion.PERFIL_EXPONENCIAL)
    peso_t1: Mapped[float] = mapped_column(Float, default=PESOS_INICIALES["t1"])
    peso_t2: Mapped[float] = mapped_column(Float, default=PESOS_INICIALES["t2"])
    peso_t3: Mapped[float] = mapped_column(Float, default=PESOS_INICIALES["t3"])
    peso_t4: Mapped[float] = mapped_column(Float, default=PESOS_INICIALES["t4"])
    peso_t5: Mapped[float] = mapped_column(Float, default=PESOS_INICIALES["t5"])

    carga_ref_por_medico: Mapped[float] = mapped_column(
        Float, default=saturacion.CARGA_REF_POR_MEDICO
    )
    carga_ref_por_enfermeria: Mapped[float] = mapped_column(
        Float, default=saturacion.CARGA_REF_POR_ENFERMERIA
    )
    carga_ref_por_camilla: Mapped[float] = mapped_column(
        Float, default=saturacion.CARGA_REF_POR_CAMILLA
    )
    piso_camillas: Mapped[int] = mapped_column(Integer, default=saturacion.PISO_CAMILLAS)

    umbral_amarilla: Mapped[float] = mapped_column(Float, default=saturacion.UMBRAL_AMARILLA)
    umbral_naranja: Mapped[float] = mapped_column(Float, default=saturacion.UMBRAL_NARANJA)
    umbral_roja: Mapped[float] = mapped_column(Float, default=saturacion.UMBRAL_ROJA)

    actualizado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    def a_parametros_calculo(self) -> saturacion.ParametrosCalculo:
        return saturacion.ParametrosCalculo(
            perfil_pesos=self.perfil_pesos,
            pesos={
                "t1": self.peso_t1,
                "t2": self.peso_t2,
                "t3": self.peso_t3,
                "t4": self.peso_t4,
                "t5": self.peso_t5,
            },
            carga_ref_por_medico=self.carga_ref_por_medico,
            carga_ref_por_enfermeria=self.carga_ref_por_enfermeria,
            carga_ref_por_camilla=self.carga_ref_por_camilla,
            piso_camillas=self.piso_camillas,
            umbral_amarilla=self.umbral_amarilla,
            umbral_naranja=self.umbral_naranja,
            umbral_roja=self.umbral_roja,
        )
