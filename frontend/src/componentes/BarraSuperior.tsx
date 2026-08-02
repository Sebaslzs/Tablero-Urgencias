import type { Alerta } from '../api/tipos'
import { FaroAlerta } from './FaroAlerta'
import { IconoReloj } from './Iconos'
import { fechaLarga } from '../utilidades/formato'

interface Props {
  alerta: Alerta
  etiquetaAlerta: string
  fechaHora: string | null
  antiguedad: string
}

export function BarraSuperior({ alerta, etiquetaAlerta, fechaHora, antiguedad }: Props) {
  return (
    <header className="cabecera">
      <div className="cabecera__marca">
        <img
          className="cabecera__logo"
          src="/logo-san-rafael.png"
          alt="ESE Hospital San Rafael de Girardota"
        />
        <h1 className="cabecera__nombre">San Rafael de Girardota</h1>
      </div>

      <div className="cabecera__servicio">
        <strong>Servicio de Urgencias</strong>
        Información en tiempo real
      </div>

      <div className="cabecera__derecha">
        <FaroAlerta alerta={alerta} etiqueta={etiquetaAlerta} />

        <span className="cabecera__reloj" aria-hidden="true">
          <IconoReloj />
        </span>

        <div className="cabecera__fecha">
          <strong>Actualizado {antiguedad}</strong>
          {fechaHora ? fechaLarga(fechaHora) : 'sin registros'}
          <p className="cabecera__auto">Esta pantalla se actualiza sola cada 20 segundos.</p>
        </div>
      </div>
    </header>
  )
}
