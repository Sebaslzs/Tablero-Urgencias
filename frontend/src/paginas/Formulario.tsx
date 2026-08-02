import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { api, cerrarSesion, leerNombre } from '../api/cliente'
import type { CalculoPrevio, CapturaRegistro, RegistroGuardado } from '../api/tipos'
import { CampoNumero } from '../componentes/CampoNumero'
import { GestionAvisos } from '../componentes/GestionAvisos'
import { fechaHora, hora, unDecimal } from '../utilidades/formato'

const CAPTURA_VACIA: CapturaRegistro = {
  t1: 0,
  t2: 0,
  t3: 0,
  t4: 0,
  t5: 0,
  medicos: 0,
  enfermeras: 0,
  auxiliares: 0,
  camillas_totales: 0,
  camillas_ocupadas: 0,
  notas: '',
}

export function Formulario() {
  const navegar = useNavigate()
  const [captura, setCaptura] = useState<CapturaRegistro>(CAPTURA_VACIA)
  const [previo, setPrevio] = useState<CalculoPrevio | null>(null)
  const [historial, setHistorial] = useState<RegistroGuardado[]>([])
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [exito, setExito] = useState<string | null>(null)

  const actualizar = <C extends keyof CapturaRegistro>(campo: C, valor: CapturaRegistro[C]) => {
    setCaptura((anterior) => ({ ...anterior, [campo]: valor }))
    setExito(null)
  }

  const cargarHistorial = useCallback(async () => {
    try {
      setHistorial(await api.historial(8))
    } catch {
      // el historial es informativo: no bloquea la captura
    }
  }, [])

  // Precarga el turno anterior: casi todo (personal, camillas) cambia poco entre registros.
  useEffect(() => {
    const precargar = async () => {
      try {
        const ultimo = await api.ultimoRegistro()
        if (ultimo) {
          setCaptura({
            t1: ultimo.t1,
            t2: ultimo.t2,
            t3: ultimo.t3,
            t4: ultimo.t4,
            t5: ultimo.t5,
            medicos: ultimo.medicos,
            enfermeras: ultimo.enfermeras,
            auxiliares: ultimo.auxiliares,
            camillas_totales: ultimo.camillas_totales,
            camillas_ocupadas: ultimo.camillas_ocupadas,
            notas: '',
          })
        }
      } catch {
        setError('No fue posible cargar el último registro.')
      }
    }
    void precargar()
    void cargarHistorial()
  }, [cargarHistorial])

  // Vista previa del índice mientras se digita, calculada siempre en el backend.
  useEffect(() => {
    const temporizador = window.setTimeout(async () => {
      try {
        setPrevio(await api.previsualizar(captura))
        setError(null)
      } catch (falla) {
        setPrevio(null)
        setError(falla instanceof Error ? falla.message : 'No fue posible calcular la saturación')
      }
    }, 300)
    return () => window.clearTimeout(temporizador)
  }, [captura])

  const guardar = async (evento: React.FormEvent) => {
    evento.preventDefault()
    setGuardando(true)
    setError(null)
    try {
      const guardado = await api.guardarRegistro(captura)
      setExito(`Publicado a las ${hora(guardado.fecha_hora)}. El tablero público ya lo muestra.`)
      setCaptura((anterior) => ({ ...anterior, notas: '' }))
      void cargarHistorial()
    } catch (falla) {
      setError(falla instanceof Error ? falla.message : 'No fue posible guardar el registro')
    } finally {
      setGuardando(false)
    }
  }

  const salir = () => {
    cerrarSesion()
    navegar('/admin/login', { replace: true })
  }

  const pacientes =
    captura.t1 + captura.t2 + captura.t3 + captura.t4 + captura.t5

  return (
    <main className="formulario">
      <div className="contenedor">
        <div className="formulario__barra">
          <div>
            <p className="marca__ese">Urgencias · registro del estado</p>
            <h1 className="formulario__titulo">{leerNombre() || 'Personal de urgencias'}</h1>
          </div>
          <div className="formulario__acciones">
            <Link to="/tablero">Ver tablero público</Link>
            <button className="boton boton--secundario" type="button" onClick={salir}>
              Salir
            </button>
          </div>
        </div>

        <form onSubmit={guardar}>
          <fieldset className="formulario__grupo">
            <legend className="formulario__titulo">Pacientes por nivel de triage</legend>
            <p className="formulario__ayuda">
              Cuente los pacientes que están en el servicio en este momento, según el triage
              asignado (Resolución 5596 de 2015). Total: {pacientes}.
            </p>
            <div className="campos">
              <CampoNumero
                etiqueta="Triage I"
                valor={captura.t1}
                onCambio={(valor) => actualizar('t1', valor)}
                ayuda="Riesgo vital"
              />
              <CampoNumero
                etiqueta="Triage II"
                valor={captura.t2}
                onCambio={(valor) => actualizar('t2', valor)}
                ayuda="Menos de 30 min"
              />
              <CampoNumero
                etiqueta="Triage III"
                valor={captura.t3}
                onCambio={(valor) => actualizar('t3', valor)}
                ayuda="Urgente"
              />
              <CampoNumero
                etiqueta="Triage IV"
                valor={captura.t4}
                onCambio={(valor) => actualizar('t4', valor)}
                ayuda="Menos urgente"
              />
              <CampoNumero
                etiqueta="Triage V"
                valor={captura.t5}
                onCambio={(valor) => actualizar('t5', valor)}
                ayuda="No urgente"
              />
            </div>
          </fieldset>

          <fieldset className="formulario__grupo">
            <legend className="formulario__titulo">Personal en turno</legend>
            <p className="formulario__ayuda">
              Solo el personal disponible para urgencias en este momento.
            </p>
            <div className="campos">
              <CampoNumero
                etiqueta="Médicos"
                valor={captura.medicos}
                onCambio={(valor) => actualizar('medicos', valor)}
              />
              <CampoNumero
                etiqueta="Enfermería"
                valor={captura.enfermeras}
                onCambio={(valor) => actualizar('enfermeras', valor)}
                ayuda="Profesionales"
              />
              <CampoNumero
                etiqueta="Auxiliares"
                valor={captura.auxiliares}
                onCambio={(valor) => actualizar('auxiliares', valor)}
              />
            </div>
          </fieldset>

          <fieldset className="formulario__grupo">
            <legend className="formulario__titulo">Camillas</legend>
            <p className="formulario__ayuda">
              Las camillas totales cambian poco; las ocupadas son las que hay que revisar en cada
              registro.
            </p>
            <div className="campos">
              <CampoNumero
                etiqueta="Camillas totales"
                valor={captura.camillas_totales}
                onCambio={(valor) => actualizar('camillas_totales', valor)}
              />
              <CampoNumero
                etiqueta="Camillas ocupadas"
                valor={captura.camillas_ocupadas}
                onCambio={(valor) => actualizar('camillas_ocupadas', valor)}
                maximo={captura.camillas_totales}
              />
            </div>
          </fieldset>

          {error ? <p className="error">{error}</p> : null}
          {exito ? <p className="exito">{exito}</p> : null}

          <div className="previsualizacion">
            <div className="previsualizacion__estado">
              {previo ? (
                <>
                  <span className={`distintivo distintivo--${previo.alerta}`}>
                    {previo.alerta_etiqueta}
                  </span>
                  <div>
                    <p className="numero">Índice {unDecimal(previo.indice)}</p>
                    <p className="previsualizacion__detalle">
                      Recurso limitante: {previo.recurso_limitante_etiqueta} · ocupación{' '}
                      {unDecimal(previo.ocupacion_pct)} %
                    </p>
                  </div>
                </>
              ) : (
                <p className="previsualizacion__detalle">Calculando…</p>
              )}
            </div>

            <button className="boton" type="submit" disabled={guardando}>
              {guardando ? 'Publicando…' : 'Publicar en el tablero'}
            </button>
          </div>
        </form>

        <GestionAvisos />

        {historial.length > 0 ? (
          <section className="formulario__grupo">
            <h2 className="formulario__titulo">Últimos registros</h2>
            <table className="historial">
              <thead>
                <tr>
                  <th>Fecha y hora</th>
                  <th>Pacientes</th>
                  <th>Índice</th>
                  <th>Alerta</th>
                  <th>Limitante</th>
                </tr>
              </thead>
              <tbody>
                {historial.map((registro) => (
                  <tr key={registro.id}>
                    <td>{fechaHora(registro.fecha_hora)}</td>
                    <td className="numero">
                      {registro.t1 + registro.t2 + registro.t3 + registro.t4 + registro.t5}
                    </td>
                    <td className="numero">{unDecimal(registro.indice)}</td>
                    <td>{registro.alerta}</td>
                    <td>{registro.recurso_limitante}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        ) : null}
      </div>
    </main>
  )
}
