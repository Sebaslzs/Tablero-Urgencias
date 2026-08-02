import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { api, guardarSesion } from '../api/cliente'

export function Login() {
  const navegar = useNavigate()
  const [usuario, setUsuario] = useState('')
  const [clave, setClave] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [enviando, setEnviando] = useState(false)

  const enviar = async (evento: React.FormEvent) => {
    evento.preventDefault()
    setEnviando(true)
    setError(null)
    try {
      guardarSesion(await api.ingresar(usuario.trim(), clave))
      navegar('/admin/registro', { replace: true })
    } catch (falla) {
      setError(falla instanceof Error ? falla.message : 'No fue posible ingresar')
    } finally {
      setEnviando(false)
    }
  }

  return (
    <main className="acceso">
      <div className="acceso__panel">
        <img
          className="acceso__logo"
          src="/logo-san-rafael.png"
          alt="ESE Hospital San Rafael de Girardota"
        />
        <h1 className="acceso__titulo">Registro del estado de urgencias</h1>
        <p className="formulario__ayuda">
          Acceso solo para el personal autorizado del servicio.
        </p>

        <form className="acceso__form" onSubmit={enviar}>
          <label className="campo">
            <span className="campo__etiqueta">Usuario</span>
            <span className="campo__control">
              <input
                className="campo__entrada campo__entrada--texto"
                autoComplete="username"
                value={usuario}
                onChange={(evento) => setUsuario(evento.currentTarget.value)}
                required
              />
            </span>
          </label>

          <label className="campo">
            <span className="campo__etiqueta">Clave</span>
            <span className="campo__control">
              <input
                className="campo__entrada campo__entrada--texto"
                type="password"
                autoComplete="current-password"
                value={clave}
                onChange={(evento) => setClave(evento.currentTarget.value)}
                required
              />
            </span>
          </label>

          <button className="boton" type="submit" disabled={enviando}>
            {enviando ? 'Ingresando…' : 'Ingresar'}
          </button>
        </form>

        {error ? <p className="error">{error}</p> : null}
      </div>
    </main>
  )
}
