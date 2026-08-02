import { IconoCamilla } from './Iconos'

interface Props {
  totales: number
  ocupadas: number
}

export function PanelCamillas({ totales, ocupadas }: Props) {
  return (
    <section className="tarjeta">
      <h2 className="tarjeta__titulo">Camillas</h2>
      <p className="tarjeta__intro">
        Cuando todas están ocupadas, hay que esperar a que se desocupe una para recibir a la
        siguiente persona.
      </p>

      <div className="camillas">
        <div className="camillas__fila">
          <span className="camillas__icono" aria-hidden="true">
            <IconoCamilla />
          </span>
          <span className="camillas__rotulo">Camillas totales</span>
          <span className="camillas__valor numero">{totales}</span>
        </div>

        <div className="camillas__fila">
          <span className="camillas__icono camillas__icono--ocupadas" aria-hidden="true">
            <IconoCamilla />
          </span>
          <span className="camillas__rotulo">Camillas ocupadas</span>
          <span className="camillas__valor numero">{ocupadas}</span>
        </div>
      </div>
    </section>
  )
}
