interface Props {
  etiqueta: string
  valor: number
  onCambio: (valor: number) => void
  maximo?: number
  ayuda?: string
}

export function CampoNumero({ etiqueta, valor, onCambio, maximo = 999, ayuda }: Props) {
  const ajustar = (delta: number) => {
    onCambio(Math.min(Math.max(valor + delta, 0), maximo))
  }

  return (
    <label className="campo">
      <span className="campo__etiqueta">{etiqueta}</span>
      <span className="campo__control">
        <button
          type="button"
          className="campo__boton"
          onClick={() => ajustar(-1)}
          aria-label={`Restar uno a ${etiqueta}`}
        >
          −
        </button>
        <input
          className="campo__entrada"
          type="number"
          inputMode="numeric"
          min={0}
          max={maximo}
          value={valor}
          onFocus={(evento) => evento.currentTarget.select()}
          onChange={(evento) => {
            const numero = Number.parseInt(evento.currentTarget.value, 10)
            onCambio(Number.isNaN(numero) ? 0 : Math.min(Math.max(numero, 0), maximo))
          }}
        />
        <button
          type="button"
          className="campo__boton"
          onClick={() => ajustar(1)}
          aria-label={`Sumar uno a ${etiqueta}`}
        >
          +
        </button>
      </span>
      {ayuda ? <span className="campo__ayuda">{ayuda}</span> : null}
    </label>
  )
}
