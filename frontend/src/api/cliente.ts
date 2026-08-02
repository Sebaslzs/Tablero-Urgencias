import type {
  Aviso,
  AvisoActualizar,
  AvisoCrear,
  AvisoPublico,
  CalculoPrevio,
  CapturaRegistro,
  EstadoPublico,
  PuntoSerie,
  RegistroGuardado,
  Sesion,
} from './tipos'

const CLAVE_TOKEN = 'tablero_urgencias_token'
const CLAVE_NOMBRE = 'tablero_urgencias_nombre'

export class ErrorApi extends Error {
  constructor(
    mensaje: string,
    public readonly estado: number,
  ) {
    super(mensaje)
  }
}

export function leerToken(): string | null {
  return localStorage.getItem(CLAVE_TOKEN)
}

export function leerNombre(): string {
  return localStorage.getItem(CLAVE_NOMBRE) ?? ''
}

export function guardarSesion(sesion: Sesion): void {
  localStorage.setItem(CLAVE_TOKEN, sesion.access_token)
  localStorage.setItem(CLAVE_NOMBRE, sesion.nombre)
}

export function cerrarSesion(): void {
  localStorage.removeItem(CLAVE_TOKEN)
  localStorage.removeItem(CLAVE_NOMBRE)
}

async function pedir<T>(ruta: string, opciones: RequestInit = {}, conToken = false): Promise<T> {
  const encabezados = new Headers(opciones.headers)
  if (opciones.body) encabezados.set('Content-Type', 'application/json')
  if (conToken) {
    const token = leerToken()
    if (token) encabezados.set('Authorization', `Bearer ${token}`)
  }

  const respuesta = await fetch(`/api${ruta}`, { ...opciones, headers: encabezados })

  if (!respuesta.ok) {
    let detalle = `Error ${respuesta.status}`
    try {
      const cuerpo = await respuesta.json()
      if (typeof cuerpo?.detail === 'string') detalle = cuerpo.detail
      else if (Array.isArray(cuerpo?.detail) && cuerpo.detail[0]?.msg) detalle = cuerpo.detail[0].msg
    } catch {
      // respuesta sin cuerpo JSON
    }
    if (respuesta.status === 401 && conToken) cerrarSesion()
    throw new ErrorApi(detalle, respuesta.status)
  }

  if (respuesta.status === 204) return undefined as T
  return (await respuesta.json()) as T
}

export const api = {
  estadoPublico: () => pedir<EstadoPublico>('/publico/estado'),
  seriePublica: (horas = 24) => pedir<PuntoSerie[]>(`/publico/serie?horas=${horas}`),
  avisosPublicos: () => pedir<AvisoPublico[]>('/publico/avisos'),

  ingresar: (usuario: string, clave: string) =>
    pedir<Sesion>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ usuario, clave }),
    }),

  verificarSesion: () => pedir<{ usuario: string; nombre: string }>('/auth/yo', {}, true),

  previsualizar: (captura: CapturaRegistro) =>
    pedir<CalculoPrevio>(
      '/admin/previsualizar',
      { method: 'POST', body: JSON.stringify(captura) },
      true,
    ),

  guardarRegistro: (captura: CapturaRegistro) =>
    pedir<RegistroGuardado>(
      '/admin/registros',
      { method: 'POST', body: JSON.stringify(captura) },
      true,
    ),

  ultimoRegistro: () => pedir<RegistroGuardado | null>('/admin/ultimo', {}, true),

  historial: (limite = 10) =>
    pedir<RegistroGuardado[]>(`/admin/registros?limite=${limite}`, {}, true),

  avisos: () => pedir<Aviso[]>('/admin/avisos', {}, true),

  crearAviso: (datos: AvisoCrear) =>
    pedir<Aviso>('/admin/avisos', { method: 'POST', body: JSON.stringify(datos) }, true),

  actualizarAviso: (id: number, cambios: AvisoActualizar) =>
    pedir<Aviso>(`/admin/avisos/${id}`, { method: 'PATCH', body: JSON.stringify(cambios) }, true),

  eliminarAviso: (id: number) =>
    pedir<void>(`/admin/avisos/${id}`, { method: 'DELETE' }, true),
}
