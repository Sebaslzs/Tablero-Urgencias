export const NIVELES = [
  { clave: 'I', numero: 1, descripcion: 'Riesgo vital, se atiende de inmediato' },
  { clave: 'II', numero: 2, descripcion: 'Atención en menos de 30 minutos' },
  { clave: 'III', numero: 3, descripcion: 'Urgente, pero estable' },
  { clave: 'IV', numero: 4, descripcion: 'Menos urgente' },
  { clave: 'V', numero: 5, descripcion: 'Puede esperar' },
] as const

interface Props {
  triage: Record<string, number>
}

export function PanelTriage({ triage }: Props) {
  const conteos = NIVELES.map((nivel) => triage[nivel.clave] ?? 0)
  const maximo = Math.max(1, ...conteos)

  // Un nivel con uno o dos pacientes queda en un hilo invisible al lado de uno con
  // quince, asi que la columna nunca baja del 12% mientras haya alguien.
  const altura = (conteo: number) => (conteo === 0 ? 0 : Math.max(12, (conteo / maximo) * 100))

  return (
    <section className="tarjeta">
      <h2 className="tarjeta__titulo">Quiénes están siendo atendidos ahora</h2>
      <p className="tarjeta__intro">
        Aquí no se atiende por orden de llegada sino por gravedad. Si alguien pasó antes que
        usted, es porque su caso no podía esperar.
      </p>

      <div className="triage__columnas">
        {NIVELES.map((nivel, indice) => (
          <div key={nivel.clave} className={`triage__nivel triage__nivel--${nivel.numero}`}>
            <div className="triage__pista" aria-hidden="true">
              <div className="triage__barra" style={{ height: `${altura(conteos[indice])}%` }} />
            </div>
            {/* La descripcion de cada nivel no se repite aqui: vive en la leyenda del pie. */}
            <div className="triage__datos">
              <p className="triage__etiqueta">Triage {nivel.clave}</p>
              <p className="triage__conteo numero">{conteos[indice]}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
