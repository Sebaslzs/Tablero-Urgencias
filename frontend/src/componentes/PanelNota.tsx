import { useEffect, useState } from 'react'

import type { AvisoPublico } from '../api/tipos'

interface Props {
  mensajes: string[]
  avisos: AvisoPublico[]
}

const INTERVALO_ROTACION_MS = 8000

/**
 * Explicar el "por qué" es el segundo objetivo del tablero: arriba, los mensajes que
 * calcula el backend a partir de las cifras (sin cambios); abajo, los avisos que
 * escribe el personal — independientes del conteo de pacientes, en letra más grande
 * para leerse de lejos, y rotando solos cuando hay más de uno activo.
 */
export function PanelNota({ mensajes, avisos }: Props) {
  const [posicion, setPosicion] = useState(0)

  // Si cambia la cantidad de avisos (se agregó o se apagó uno), volver al primero
  // en vez de quedar apuntando a un índice que ya no existe.
  useEffect(() => {
    setPosicion(0)
  }, [avisos.length])

  useEffect(() => {
    if (avisos.length < 2) return
    const temporizador = window.setInterval(() => {
      setPosicion((anterior) => (anterior + 1) % avisos.length)
    }, INTERVALO_ROTACION_MS)
    return () => window.clearInterval(temporizador)
  }, [avisos.length])

  const avisoActual = avisos[posicion] ?? null

  return (
    <section className="tarjeta">
      <h2 className="tarjeta__titulo">Por qué el servicio está así</h2>

      <div className="nota">
        {mensajes.slice(0, 2).map((mensaje) => (
          <p key={mensaje} className="nota__item">
            <span className="nota__marca" aria-hidden="true" />
            <span>{mensaje}</span>
          </p>
        ))}
      </div>

      <div className="avisos" aria-live="polite">
        {avisoActual ? (
          <p className="avisos__texto">
            <strong>Aviso del equipo: </strong>
            {avisoActual.texto}
          </p>
        ) : (
          <p className="avisos__texto avisos__texto--vacio">
            El equipo no ha reportado novedades por ahora.
          </p>
        )}

        {avisos.length > 1 ? (
          <div className="avisos__puntos" aria-hidden="true">
            {avisos.map((aviso, indice) => (
              <span
                key={aviso.id}
                className={
                  indice === posicion ? 'avisos__punto avisos__punto--activo' : 'avisos__punto'
                }
              />
            ))}
          </div>
        ) : null}
      </div>
    </section>
  )
}
