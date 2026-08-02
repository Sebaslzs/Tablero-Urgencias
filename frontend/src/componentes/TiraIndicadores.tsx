import type { EstadoPublico } from '../api/tipos'
import { unDecimal } from '../utilidades/formato'

interface Props {
  estado: EstadoPublico
}

export function TiraIndicadores({ estado }: Props) {
  const enfermeriaTotal = estado.enfermeras + estado.auxiliares

  return (
    <section className="tira">
      <div className="tira__celda">
        <p className="tira__rotulo">Personas en urgencias</p>
        <p className="tira__valor numero">{estado.pacientes_total}</p>
        <p className="tira__detalle">Esperando o siendo atendidas ahora mismo.</p>
      </div>

      <div className="tira__celda">
        <p className="tira__rotulo">Médicos</p>
        <p className="tira__valor numero">{estado.medicos}</p>
        <p className="tira__detalle">Atendiendo en este turno.</p>
      </div>

      <div className="tira__celda">
        <p className="tira__rotulo">Enfermería</p>
        <p className="tira__valor numero">{enfermeriaTotal}</p>
        <p className="tira__detalle">
          {estado.enfermeras} de enfermería y {estado.auxiliares} auxiliares acompañando la
          atención.
        </p>
      </div>

      <div className="tira__celda">
        <p className="tira__rotulo">Camillas disponibles</p>
        <p className="tira__valor numero">
          {estado.camillas_disponibles}
          <span className="tira__unidad">de {estado.camillas_totales}</span>
        </p>
        <p className="tira__detalle">
          Hay {unDecimal(estado.ocupacion_pct)} % de las camillas ocupadas.
        </p>
      </div>
    </section>
  )
}
