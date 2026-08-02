import { useValorAnimado } from '../hooks/useValorAnimado'
import type { Umbrales } from '../api/tipos'
import { unDecimal } from '../utilidades/formato'

const CENTRO = 100
const RADIO = 78
const GROSOR = 17
const LARGO_ARCO = Math.PI * RADIO

interface Props {
  indice: number
  umbrales: Umbrales
}

function punto(fraccion: number, radio: number) {
  const angulo = Math.PI * (1 - Math.min(Math.max(fraccion, 0), 1))
  return {
    x: CENTRO + radio * Math.cos(angulo),
    y: CENTRO - radio * Math.sin(angulo),
  }
}

export function IndicadorSaturacion({ indice, umbrales }: Props) {
  const maximo = umbrales.roja * 1.4
  const animado = useValorAnimado(indice)
  const fraccion = Math.min(animado / maximo, 1)
  const arco = `M ${CENTRO - RADIO} ${CENTRO} A ${RADIO} ${RADIO} 0 0 1 ${CENTRO + RADIO} ${CENTRO}`

  return (
    <div className="indicador">
      <svg
        className="indicador__svg"
        viewBox="0 0 200 124"
        role="img"
        aria-label={`Índice de saturación ${unDecimal(indice)} de ${unDecimal(maximo)}`}
      >
        <path d={arco} fill="none" stroke="rgba(255,255,255,0.26)" strokeWidth={GROSOR} />
        <path
          d={arco}
          fill="none"
          stroke="#fff"
          strokeWidth={GROSOR}
          strokeDasharray={`${fraccion * LARGO_ARCO} ${LARGO_ARCO}`}
        />
        {[umbrales.amarilla, umbrales.naranja, umbrales.roja].map((umbral) => {
          const f = umbral / maximo
          const interno = punto(f, RADIO - GROSOR / 2)
          const externo = punto(f, RADIO + GROSOR / 2)
          return (
            <line
              key={umbral}
              x1={interno.x}
              y1={interno.y}
              x2={externo.x}
              y2={externo.y}
              stroke="rgba(255,255,255,0.6)"
              strokeWidth="2"
            />
          )
        })}
        <text
          x={CENTRO - RADIO}
          y={CENTRO + 20}
          fill="rgba(255,255,255,0.85)"
          fontSize="13"
          textAnchor="middle"
        >
          0
        </text>
        <text
          x={CENTRO + RADIO}
          y={CENTRO + 20}
          fill="rgba(255,255,255,0.85)"
          fontSize="13"
          textAnchor="middle"
        >
          {unDecimal(maximo)}
        </text>
      </svg>

      <div>
        <p className="indicador__valor numero">{unDecimal(animado)}</p>
        <p className="indicador__leyenda">
          Qué tan lleno está el servicio. Sobre {unDecimal(umbrales.roja)} llegamos al límite.
        </p>
      </div>
    </div>
  )
}
