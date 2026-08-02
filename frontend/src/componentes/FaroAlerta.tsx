import type { Alerta } from '../api/tipos'

interface Props {
  alerta: Alerta
  etiqueta: string
}

/**
 * Luz de semáforo del encabezado. Verde queda fija; los tres niveles de alerta
 * parpadean cada vez más rápido. El nivel también va en texto: el parpadeo nunca es
 * el único indicio del estado.
 */
export function FaroAlerta({ alerta, etiqueta }: Props) {
  return (
    <p className={`faro faro--${alerta}`} role="status" aria-live="polite">
      <span className="faro__luz" aria-hidden="true" />
      <span className="faro__texto">{etiqueta}</span>
    </p>
  )
}
