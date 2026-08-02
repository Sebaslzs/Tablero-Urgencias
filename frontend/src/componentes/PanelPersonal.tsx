import { IconoPersona } from './Iconos'

interface Props {
  medicos: number
  enfermeras: number
  auxiliares: number
}

export function PanelPersonal({ medicos, enfermeras, auxiliares }: Props) {
  const filas = [
    { clave: 'medicos', rotulo: 'Médicos', detalle: null, valor: medicos },
    { clave: 'enfermeria', rotulo: 'Enfermería', detalle: 'Profesionales', valor: enfermeras },
    { clave: 'auxiliares', rotulo: 'Auxiliares', detalle: null, valor: auxiliares },
  ]

  return (
    <section className="tarjeta">
      <h2 className="tarjeta__titulo">Quiénes lo están atendiendo</h2>
      <p className="tarjeta__intro">
        Este es el equipo que está atendiendo urgencias en este momento.
      </p>

      <div className="personal">
        {filas.map((fila) => (
          <div key={fila.clave} className="personal__fila">
            <span className={`personal__icono personal__icono--${fila.clave}`} aria-hidden="true">
              <IconoPersona />
            </span>
            <span className="personal__texto">
              <span className="personal__rotulo">{fila.rotulo}</span>
              {fila.detalle ? <span className="personal__detalle">{fila.detalle}</span> : null}
            </span>
            <span className="personal__valor numero">{fila.valor}</span>
          </div>
        ))}
      </div>
    </section>
  )
}
