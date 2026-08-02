from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SolicitudLogin(BaseModel):
    usuario: str
    clave: str


class RespuestaToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nombre: str
    usuario: str


class UsuarioActual(BaseModel):
    usuario: str
    nombre: str


class RegistroCrear(BaseModel):
    fecha_hora: datetime | None = None

    t1: int = Field(0, ge=0, le=999)
    t2: int = Field(0, ge=0, le=999)
    t3: int = Field(0, ge=0, le=999)
    t4: int = Field(0, ge=0, le=999)
    t5: int = Field(0, ge=0, le=999)

    medicos: int = Field(0, ge=0, le=999)
    enfermeras: int = Field(0, ge=0, le=999)
    auxiliares: int = Field(0, ge=0, le=999)

    camillas_totales: int = Field(0, ge=0, le=999)
    camillas_ocupadas: int = Field(0, ge=0, le=999)

    notas: str | None = Field(None, max_length=1000)

    @model_validator(mode="after")
    def validar_camillas(self) -> "RegistroCrear":
        if self.camillas_ocupadas > self.camillas_totales:
            raise ValueError("Las camillas ocupadas no pueden superar las camillas totales")
        return self


class RegistroRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_hora: datetime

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

    notas: str | None

    carga: float
    indice: float
    r_medicos: float
    r_enfermeria: float
    r_camillas: float
    recurso_limitante: str
    ocupacion_pct: float
    alerta: str
    perfil_pesos: str

    registrado_por: str | None


class AvisoCrear(BaseModel):
    texto: str = Field(..., min_length=1, max_length=280)
    expira_en: datetime | None = None


class AvisoActualizar(BaseModel):
    texto: str | None = Field(None, min_length=1, max_length=280)
    activo: bool | None = None
    expira_en: datetime | None = None


class AvisoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    texto: str
    activo: bool
    creado_en: datetime
    creado_por: str | None
    expira_en: datetime | None


class AvisoPublico(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    texto: str


class CalculoPrevio(BaseModel):
    carga: float
    indice: float
    r_medicos: float
    r_enfermeria: float
    r_camillas: float
    recurso_limitante: str
    recurso_limitante_etiqueta: str
    ocupacion_pct: float
    alerta: str
    alerta_etiqueta: str


class Umbrales(BaseModel):
    amarilla: float
    naranja: float
    roja: float


class EstadoPublico(BaseModel):
    disponible: bool
    fecha_hora: datetime | None = None
    antiguedad_minutos: int | None = None
    dato_desactualizado: bool = False

    pacientes_total: int = 0
    triage: dict[str, int] = {}

    medicos: int = 0
    enfermeras: int = 0
    auxiliares: int = 0

    camillas_totales: int = 0
    camillas_ocupadas: int = 0
    camillas_disponibles: int = 0
    ocupacion_pct: float = 0.0

    indice: float = 0.0
    alerta: str = "verde"
    alerta_etiqueta: str = "Normal"
    recurso_limitante: str = "medicos"
    recurso_limitante_etiqueta: str = ""
    umbrales: Umbrales = Umbrales(amarilla=1.5, naranja=2.0, roja=2.5)

    mensajes: list[str] = []
    notas: str | None = None


class PuntoSerie(BaseModel):
    fecha_hora: datetime
    indice: float
    alerta: str
    pacientes_total: int
    ocupacion_pct: float


class ParametrosRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    perfil_pesos: str
    peso_t1: float
    peso_t2: float
    peso_t3: float
    peso_t4: float
    peso_t5: float
    carga_ref_por_medico: float
    carga_ref_por_enfermeria: float
    carga_ref_por_camilla: float
    piso_camillas: int
    umbral_amarilla: float
    umbral_naranja: float
    umbral_roja: float
    actualizado_en: datetime


class ParametrosActualizar(BaseModel):
    perfil_pesos: str | None = None
    peso_t1: float | None = Field(None, gt=0)
    peso_t2: float | None = Field(None, gt=0)
    peso_t3: float | None = Field(None, gt=0)
    peso_t4: float | None = Field(None, gt=0)
    peso_t5: float | None = Field(None, gt=0)
    carga_ref_por_medico: float | None = Field(None, gt=0)
    carga_ref_por_enfermeria: float | None = Field(None, gt=0)
    carga_ref_por_camilla: float | None = Field(None, gt=0)
    piso_camillas: int | None = Field(None, ge=1)
    umbral_amarilla: float | None = Field(None, gt=0)
    umbral_naranja: float | None = Field(None, gt=0)
    umbral_roja: float | None = Field(None, gt=0)
