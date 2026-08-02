import { useCallback, useEffect, useState } from 'react'

import { api } from '../api/cliente'
import type { AvisoPublico, EstadoPublico, PuntoSerie } from '../api/tipos'

const INTERVALO_MS = 20_000

interface Resultado {
  estado: EstadoPublico | null
  serie: PuntoSerie[]
  avisos: AvisoPublico[]
  cargando: boolean
  error: string | null
}

/** Refresca solo: cuando el jefe guarda, el tablero cambia sin recargar la pagina. */
export function useEstadoPublico(): Resultado {
  const [estado, setEstado] = useState<EstadoPublico | null>(null)
  const [serie, setSerie] = useState<PuntoSerie[]>([])
  const [avisos, setAvisos] = useState<AvisoPublico[]>([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const consultar = useCallback(async () => {
    try {
      const [nuevoEstado, nuevaSerie, nuevosAvisos] = await Promise.all([
        api.estadoPublico(),
        api.seriePublica(24),
        api.avisosPublicos(),
      ])
      setEstado(nuevoEstado)
      setSerie(nuevaSerie)
      setAvisos(nuevosAvisos)
      setError(null)
    } catch {
      setError('No fue posible consultar el estado del servicio.')
    } finally {
      setCargando(false)
    }
  }, [])

  useEffect(() => {
    void consultar()
    const temporizador = window.setInterval(() => void consultar(), INTERVALO_MS)

    const alVolver = () => {
      if (document.visibilityState === 'visible') void consultar()
    }
    document.addEventListener('visibilitychange', alVolver)

    return () => {
      window.clearInterval(temporizador)
      document.removeEventListener('visibilitychange', alVolver)
    }
  }, [consultar])

  return { estado, serie, avisos, cargando, error }
}
