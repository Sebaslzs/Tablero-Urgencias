import { BarraSuperior } from '../componentes/BarraSuperior'
import { GraficoTendencia } from '../componentes/GraficoTendencia'
import { PanelCamillas } from '../componentes/PanelCamillas'
import { PanelEstado } from '../componentes/PanelEstado'
import { PanelNota } from '../componentes/PanelNota'
import { PanelPersonal } from '../componentes/PanelPersonal'
import { PanelTriage } from '../componentes/PanelTriage'
import { PieTablero } from '../componentes/PieTablero'
import { TiraIndicadores } from '../componentes/TiraIndicadores'
import { useEstadoPublico } from '../hooks/useEstadoPublico'
import { antiguedadTexto } from '../utilidades/formato'

export function TableroPublico() {
  const { estado, serie, avisos, cargando, error } = useEstadoPublico()

  if (cargando) {
    return (
      <div className="pantalla-mensaje">
        <p className="pantalla-mensaje__texto">Consultando el estado del servicio de urgencias…</p>
      </div>
    )
  }

  if (error || !estado || !estado.disponible) {
    return (
      <div className="pantalla-mensaje">
        <div>
          <h1 className="pantalla-mensaje__titulo">Todavía no hay información publicada</h1>
          <p className="pantalla-mensaje__texto">
            {error ??
              'El equipo de urgencias aún no ha registrado cómo está el servicio. Si necesita atención, acérquese al mostrador o llame al 123.'}
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="marco">
      <BarraSuperior
        alerta={estado.alerta}
        etiquetaAlerta={estado.alerta_etiqueta}
        fechaHora={estado.fecha_hora}
        antiguedad={antiguedadTexto(estado.antiguedad_minutos)}
      />

      <div className="fila fila--estado">
        <PanelEstado
          alerta={estado.alerta}
          etiqueta={estado.alerta_etiqueta}
          indice={estado.indice}
          umbrales={estado.umbrales}
          desactualizado={estado.dato_desactualizado}
        />
        <TiraIndicadores estado={estado} />
      </div>

      <div className="fila fila--paneles">
        <PanelTriage triage={estado.triage} />
        <PanelPersonal
          medicos={estado.medicos}
          enfermeras={estado.enfermeras}
          auxiliares={estado.auxiliares}
        />
        <PanelCamillas totales={estado.camillas_totales} ocupadas={estado.camillas_ocupadas} />
      </div>

      <div className="fila fila--analisis">
        <GraficoTendencia serie={serie} umbrales={estado.umbrales} />
        <PanelNota mensajes={estado.mensajes} avisos={avisos} />
      </div>

      <div className="fila fila--pie">
        <PieTablero />
      </div>
    </div>
  )
}
