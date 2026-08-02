import { NIVELES } from './PanelTriage'
import { IconoEscudo, IconoTelefono } from './Iconos'

export function PieTablero() {
  return (
    <>
      <aside className="aviso123">
        <span className="aviso123__icono" aria-hidden="true">
          <IconoTelefono />
        </span>
        <div>
          <p className="aviso123__titulo">Si hay una vida en riesgo</p>
          <p className="aviso123__texto">
            No espere ni mire esta pantalla: llame al{' '}
            <span className="aviso123__linea">123</span> o venga de inmediato. Urgencias lo
            atiende siempre, sin importar el color.
          </p>
        </div>
      </aside>

      <div className="leyenda">
        <p className="leyenda__titulo">Niveles de triage</p>
        <div className="leyenda__items">
          {NIVELES.map((nivel) => (
            <span key={nivel.clave} className="leyenda__item">
              <span
                className={`leyenda__punto leyenda__punto--${nivel.numero}`}
                aria-hidden="true"
              />
              <strong>{nivel.clave}</strong> {nivel.descripcion}
            </span>
          ))}
        </div>
        <p className="leyenda__item">
          ESE Hospital San Rafael de Girardota · Información general del servicio, sin datos de
          ningún paciente.
        </p>
      </div>

      <aside className="gravedad">
        <span className="gravedad__icono" aria-hidden="true">
          <IconoEscudo />
        </span>
        <p className="gravedad__texto">
          Gracias por su comprensión. Cuando el servicio está lleno, esperar en casa si su caso es
          leve nos ayuda a atender más rápido a quien está en riesgo.
        </p>
      </aside>
    </>
  )
}
