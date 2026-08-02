interface Props {
  tamano?: number
}

const base = (tamano: number) => ({
  width: tamano,
  height: tamano,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.8,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
})

export function IconoAlerta({ tamano = 26 }: Props) {
  return (
    <svg {...base(tamano)} strokeWidth={1.9}>
      <path d="M12 4.5 2.8 20h18.4z" />
      <path d="M12 10v4.2" />
      <path d="M12 17.2h.01" />
    </svg>
  )
}

export function IconoEscudo({ tamano = 22 }: Props) {
  return (
    <svg {...base(tamano)}>
      <path d="M12 3l7 3v5.4c0 4.3-2.9 7.9-7 9.6-4.1-1.7-7-5.3-7-9.6V6z" />
      <path d="m9 12 2.2 2.2L15.4 10" />
    </svg>
  )
}

export function IconoReloj({ tamano = 22 }: Props) {
  return (
    <svg {...base(tamano)}>
      <rect x="3" y="5" width="18" height="16" rx="2.5" />
      <path d="M3 10h18M8 3v4M16 3v4" />
      <path d="M12 13.4V16l1.8 1.1" />
    </svg>
  )
}

export function IconoPersona({ tamano = 18 }: Props) {
  return (
    <svg {...base(tamano)}>
      <circle cx="12" cy="8" r="3.4" />
      <path d="M5.5 20a6.5 6.5 0 0 1 13 0" />
    </svg>
  )
}

export function IconoCamilla({ tamano = 20 }: Props) {
  return (
    <svg {...base(tamano)}>
      <path d="M3 8v11M3 18h18v-4a3 3 0 0 0-3-3H3" />
      <path d="M21 18v1.6" />
      <circle cx="7.5" cy="10.5" r="2" />
    </svg>
  )
}

export function IconoTelefono({ tamano = 20 }: Props) {
  return (
    <svg {...base(tamano)}>
      <path d="M6.3 3.5h3l1.5 3.7-1.9 1.4a11.4 11.4 0 0 0 5.5 5.5l1.4-1.9 3.7 1.5v3a1.8 1.8 0 0 1-2 1.8A15.8 15.8 0 0 1 4.5 5.5a1.8 1.8 0 0 1 1.8-2z" />
    </svg>
  )
}
