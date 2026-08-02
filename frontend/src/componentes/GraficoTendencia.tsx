import {
  Area,
  AreaChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { PuntoSerie, Umbrales } from '../api/tipos'
import { hora, unDecimal } from '../utilidades/formato'

interface Props {
  serie: PuntoSerie[]
  umbrales: Umbrales
}

export function GraficoTendencia({ serie, umbrales }: Props) {
  const datos = serie.map((punto) => ({
    etiqueta: hora(punto.fecha_hora),
    indice: punto.indice,
  }))

  return (
    <section className="tarjeta">
      <h2 className="tarjeta__titulo">Cómo ha estado en las últimas 24 horas</h2>
      <p className="tarjeta__intro">
        Hay horas más tranquilas que otras. Si su caso puede esperar, esta curva ayuda a escoger
        un mejor momento para venir.
      </p>

      <div className="grafico">
        {datos.length < 2 ? (
          <p className="tarjeta__intro">
            Todavía no hay suficientes registros de hoy para dibujar la curva.
          </p>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={datos} margin={{ top: 10, right: 10, bottom: 0, left: -20 }}>
              <defs>
                <linearGradient id="degradadoIndice" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#1b7f79" stopOpacity={0.34} />
                  <stop offset="100%" stopColor="#1b7f79" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="rgba(11,29,46,0.07)" vertical={false} />
              <XAxis
                dataKey="etiqueta"
                interval="preserveStartEnd"
                minTickGap={64}
                tick={{ fontSize: 11, fill: '#5a7183' }}
                stroke="rgba(11,29,46,0.16)"
                tickLine={false}
              />
              <YAxis
                tick={{ fontSize: 11, fill: '#5a7183' }}
                stroke="rgba(11,29,46,0.16)"
                tickLine={false}
                width={44}
                tickCount={4}
              />
              <Tooltip
                formatter={(valor) => [unDecimal(Number(valor)), 'Índice']}
                labelFormatter={(etiqueta) => `Hora ${String(etiqueta)}`}
                contentStyle={{
                  fontFamily: "'IBM Plex Sans', sans-serif",
                  fontSize: 13,
                  border: '1px solid var(--linea)',
                  borderRadius: 8,
                }}
              />
              <ReferenceLine y={umbrales.amarilla} stroke="#e0b01f" strokeDasharray="4 4" />
              <ReferenceLine y={umbrales.naranja} stroke="#e2761f" strokeDasharray="4 4" />
              <ReferenceLine y={umbrales.roja} stroke="#d8352c" strokeDasharray="4 4" />
              <Area
                type="monotone"
                dataKey="indice"
                stroke="#1b7f79"
                strokeWidth={2.2}
                fill="url(#degradadoIndice)"
                animationDuration={700}
              />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </section>
  )
}
