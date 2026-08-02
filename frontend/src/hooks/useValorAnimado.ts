import { useEffect, useRef, useState } from 'react'

const DURACION = 650

/** Interpola el valor mostrado para que las cifras no salten de golpe al refrescar. */
export function useValorAnimado(destino: number): number {
  const [valor, setValor] = useState(destino)
  const valorRef = useRef(destino)

  useEffect(() => {
    const desde = valorRef.current
    if (desde === destino) return

    let cuadro = 0
    const arranque = performance.now()

    const paso = (ahora: number) => {
      const avance = Math.min((ahora - arranque) / DURACION, 1)
      const suavizado = 1 - Math.pow(1 - avance, 3)
      const actual = desde + (destino - desde) * suavizado
      valorRef.current = actual
      setValor(actual)
      if (avance < 1) cuadro = requestAnimationFrame(paso)
    }

    cuadro = requestAnimationFrame(paso)
    return () => cancelAnimationFrame(cuadro)
  }, [destino])

  return valor
}
