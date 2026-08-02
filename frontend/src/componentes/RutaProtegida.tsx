import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'

import { api, leerToken } from '../api/cliente'

interface Props {
  children: React.ReactNode
}

export function RutaProtegida({ children }: Props) {
  const [valida, setValida] = useState<boolean | null>(leerToken() ? null : false)

  useEffect(() => {
    if (!leerToken()) return
    let vigente = true
    api
      .verificarSesion()
      .then(() => vigente && setValida(true))
      .catch(() => vigente && setValida(false))
    return () => {
      vigente = false
    }
  }, [])

  if (valida === null) {
    return (
      <main className="acceso">
        <p className="previsualizacion__detalle">Verificando sesión…</p>
      </main>
    )
  }

  return valida ? <>{children}</> : <Navigate to="/admin/login" replace />
}
