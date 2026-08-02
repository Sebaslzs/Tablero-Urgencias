const formateadorHora = new Intl.DateTimeFormat('es-CO', {
  hour: '2-digit',
  minute: '2-digit',
})

const formateadorFechaHora = new Intl.DateTimeFormat('es-CO', {
  day: '2-digit',
  month: 'long',
  hour: '2-digit',
  minute: '2-digit',
})

/** El backend envia hora local del hospital sin zona: se interpreta como local. */
export function aFecha(iso: string): Date {
  return new Date(iso)
}

export function hora(iso: string): string {
  return formateadorHora.format(aFecha(iso))
}

export function fechaHora(iso: string): string {
  return formateadorFechaHora.format(aFecha(iso))
}

const formateadorDiaMes = new Intl.DateTimeFormat('es-CO', {
  day: 'numeric',
  month: 'long',
})

/** "29 de julio, 09:14 p. m." tal como aparece en el encabezado del tablero. */
export function fechaLarga(iso: string): string {
  const fecha = aFecha(iso)
  return `${formateadorDiaMes.format(fecha)}, ${formateadorHora.format(fecha)}`
}

export function antiguedadTexto(minutos: number | null): string {
  if (minutos === null) return 'sin dato'
  if (minutos <= 1) return 'hace un momento'
  if (minutos < 60) return `hace ${minutos} minutos`
  const horas = Math.floor(minutos / 60)
  if (horas === 1) return 'hace 1 hora'
  if (horas < 24) return `hace ${horas} horas`
  const dias = Math.floor(horas / 24)
  return dias === 1 ? 'hace 1 día' : `hace ${dias} días`
}

export function unDecimal(valor: number): string {
  return valor.toLocaleString('es-CO', {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  })
}
