import type { Alerta, Umbrales } from '../api/tipos'
import { IconoAlerta } from './Iconos'
import { IndicadorSaturacion } from './IndicadorSaturacion'

const FRASES: Record<Alerta, string> = {
  verde:
    'El equipo está atendiendo con normalidad. Si necesita que lo valoren, puede venir con tranquilidad.',
  amarilla:
    'Hay más gente de lo habitual esperando. Lo vamos a atender, pero hoy la espera puede ser más larga. Gracias por su paciencia.',
  naranja:
    'El servicio está muy lleno. Si su molestia puede esperar, tal vez esté más cómodo en casa o en consulta prioritaria, y así atendemos primero a quien más lo necesita.',
  roja: 'Estamos atendiendo varias urgencias graves al tiempo. Si su vida no está en riesgo, la espera va a ser larga. Gracias por acompañarnos con paciencia.',
}

interface Props {
  alerta: Alerta
  etiqueta: string
  indice: number
  umbrales: Umbrales
  desactualizado: boolean
}

export function PanelEstado({ alerta, etiqueta, indice, umbrales, desactualizado }: Props) {
  return (
    <section className={`estado estado--${alerta}`}>
      <p className="estado__rotulo">Estado del servicio de urgencias</p>

      <div className="estado__cuerpo">
        <span className="estado__icono" aria-hidden="true">
          <IconoAlerta />
        </span>

        <div className="estado__texto">
          <p className="estado__etiqueta">{etiqueta}</p>
          <p className="estado__frase">{FRASES[alerta]}</p>
          {desactualizado ? (
            <p className="estado__viejo">
              Esta información lleva más de una hora y media sin actualizarse.
            </p>
          ) : null}
        </div>

        <IndicadorSaturacion indice={indice} umbrales={umbrales} />
      </div>
    </section>
  )
}
