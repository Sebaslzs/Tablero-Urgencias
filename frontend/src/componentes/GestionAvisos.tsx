import { useCallback, useEffect, useState } from 'react'

import { api } from '../api/cliente'
import type { Aviso } from '../api/tipos'
import { fechaHora } from '../utilidades/formato'

const LIMITE_TEXTO = 280

/**
 * Avisos del turno: independientes del conteo de pacientes y personal. Se publican y
 * se apagan aquí sin tocar el formulario de cifras, y el tablero público los rota
 * solo cuando hay más de uno activo.
 */
export function GestionAvisos() {
  const [avisos, setAvisos] = useState<Aviso[]>([])
  const [texto, setTexto] = useState('')
  const [cargando, setCargando] = useState(true)
  const [publicando, setPublicando] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const cargar = useCallback(async () => {
    try {
      setAvisos(await api.avisos())
      setError(null)
    } catch {
      setError('No fue posible cargar los avisos.')
    } finally {
      setCargando(false)
    }
  }, [])

  useEffect(() => {
    void cargar()
  }, [cargar])

  const publicar = async (evento: React.FormEvent) => {
    evento.preventDefault()
    const limpio = texto.trim()
    if (!limpio) return
    setPublicando(true)
    setError(null)
    try {
      await api.crearAviso({ texto: limpio })
      setTexto('')
      await cargar()
    } catch (falla) {
      setError(falla instanceof Error ? falla.message : 'No fue posible publicar el aviso')
    } finally {
      setPublicando(false)
    }
  }

  const alternarActivo = async (aviso: Aviso) => {
    try {
      await api.actualizarAviso(aviso.id, { activo: !aviso.activo })
      await cargar()
    } catch {
      setError('No fue posible actualizar el aviso.')
    }
  }

  const borrar = async (aviso: Aviso) => {
    try {
      await api.eliminarAviso(aviso.id)
      await cargar()
    } catch {
      setError('No fue posible borrar el aviso.')
    }
  }

  return (
    <section className="formulario__grupo">
      <legend className="formulario__titulo">Avisos para la pantalla pública</legend>
      <p className="formulario__ayuda">
        Publique aquí lo que quiera comunicar en el tablero (llegada de ambulancias, refuerzo de
        turno, etc.). No hace falta actualizar el conteo de pacientes para esto. Si hay más de un
        aviso activo, el tablero los va turnando.
      </p>

      <form className="avisos-panel__formulario" onSubmit={publicar}>
        <label className="campo campo--ancho">
          <span className="campo__etiqueta">Nuevo aviso</span>
          <span className="campo__control">
            <input
              className="campo__entrada campo__entrada--texto"
              value={texto}
              maxLength={LIMITE_TEXTO}
              onChange={(evento) => setTexto(evento.currentTarget.value)}
              placeholder="Ej: Llegaron dos ambulancias al tiempo; el equipo está atendiendo esos casos."
            />
          </span>
        </label>
        <button className="boton" type="submit" disabled={publicando || !texto.trim()}>
          {publicando ? 'Publicando…' : 'Publicar aviso'}
        </button>
      </form>

      {error ? <p className="error">{error}</p> : null}

      {cargando ? (
        <p className="avisos-panel__vacio">Cargando avisos…</p>
      ) : avisos.length === 0 ? (
        <p className="avisos-panel__vacio">Todavía no hay avisos publicados.</p>
      ) : (
        <div className="avisos-panel__lista">
          {avisos.map((aviso) => (
            <div
              key={aviso.id}
              className={
                aviso.activo ? 'avisos-panel__fila' : 'avisos-panel__fila avisos-panel__fila--inactivo'
              }
            >
              <p className="avisos-panel__texto">
                {aviso.texto}
                <span className="avisos-panel__meta">
                  {aviso.activo ? 'Activo' : 'Apagado'} · publicado {fechaHora(aviso.creado_en)}
                  {aviso.creado_por ? ` por ${aviso.creado_por}` : ''}
                </span>
              </p>
              <div className="avisos-panel__acciones">
                <button
                  className="boton boton--secundario"
                  type="button"
                  onClick={() => void alternarActivo(aviso)}
                >
                  {aviso.activo ? 'Apagar' : 'Reactivar'}
                </button>
                <button
                  className="boton boton--secundario"
                  type="button"
                  onClick={() => void borrar(aviso)}
                >
                  Borrar
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  )
}
