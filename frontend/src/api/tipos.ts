export type Alerta = 'verde' | 'amarilla' | 'naranja' | 'roja'
export type RecursoLimitante = 'medicos' | 'enfermeria' | 'camillas'

export interface Umbrales {
  amarilla: number
  naranja: number
  roja: number
}

export interface EstadoPublico {
  disponible: boolean
  fecha_hora: string | null
  antiguedad_minutos: number | null
  dato_desactualizado: boolean
  pacientes_total: number
  triage: Record<string, number>
  medicos: number
  enfermeras: number
  auxiliares: number
  camillas_totales: number
  camillas_ocupadas: number
  camillas_disponibles: number
  ocupacion_pct: number
  indice: number
  alerta: Alerta
  alerta_etiqueta: string
  recurso_limitante: RecursoLimitante
  recurso_limitante_etiqueta: string
  umbrales: Umbrales
  mensajes: string[]
  notas: string | null
}

export interface PuntoSerie {
  fecha_hora: string
  indice: number
  alerta: Alerta
  pacientes_total: number
  ocupacion_pct: number
}

export interface CapturaRegistro {
  t1: number
  t2: number
  t3: number
  t4: number
  t5: number
  medicos: number
  enfermeras: number
  auxiliares: number
  camillas_totales: number
  camillas_ocupadas: number
  notas: string
}

export interface CalculoPrevio {
  carga: number
  indice: number
  r_medicos: number
  r_enfermeria: number
  r_camillas: number
  recurso_limitante: RecursoLimitante
  recurso_limitante_etiqueta: string
  ocupacion_pct: number
  alerta: Alerta
  alerta_etiqueta: string
}

export interface RegistroGuardado {
  id: number
  fecha_hora: string
  carga: number
  indice: number
  r_medicos: number
  r_enfermeria: number
  r_camillas: number
  recurso_limitante: RecursoLimitante
  ocupacion_pct: number
  alerta: Alerta
  perfil_pesos: string
  t1: number
  t2: number
  t3: number
  t4: number
  t5: number
  medicos: number
  enfermeras: number
  auxiliares: number
  camillas_totales: number
  camillas_ocupadas: number
  notas: string | null
  registrado_por: string | null
}

export interface Sesion {
  access_token: string
  token_type: string
  nombre: string
  usuario: string
}

/** Lo que ve el tablero público: solo texto, nada de autoría ni datos administrativos. */
export interface AvisoPublico {
  id: number
  texto: string
}

/** Lo que ve el personal al gestionar avisos. */
export interface Aviso {
  id: number
  texto: string
  activo: boolean
  creado_en: string
  creado_por: string | null
  expira_en: string | null
}

export interface AvisoCrear {
  texto: string
  expira_en?: string | null
}

export interface AvisoActualizar {
  texto?: string
  activo?: boolean
  expira_en?: string | null
}
