"""Escenarios de referencia para calibrar pesos y umbrales con el equipo clinico.

Uso (desde backend/):
    python -m app.escenarios
"""

from .services import saturacion


def entrada(
    t1: int,
    t2: int,
    t3: int,
    t4: int,
    t5: int,
    medicos: int,
    enfermeras: int,
    auxiliares: int,
    ocupadas: int,
    totales: int = 12,
) -> saturacion.EntradaOperativa:
    return saturacion.EntradaOperativa(
        t1=t1,
        t2=t2,
        t3=t3,
        t4=t4,
        t5=t5,
        medicos=medicos,
        enfermeras=enfermeras,
        auxiliares=auxiliares,
        camillas_totales=totales,
        camillas_ocupadas=ocupadas,
    )


def escenarios() -> list[tuple[str, saturacion.EntradaOperativa]]:
    return [
        ("Madrugada tranquila", entrada(0, 1, 3, 1, 1, 2, 2, 3, ocupadas=4)),
        ("Tarde con alta demanda de triage III", entrada(0, 3, 12, 3, 2, 3, 3, 5, ocupadas=10)),
        ("Un paciente en triage I, servicio moderado", entrada(1, 2, 6, 2, 1, 3, 3, 5, ocupadas=8)),
        ("Dos criticos y sala llena", entrada(2, 4, 10, 3, 2, 3, 3, 5, ocupadas=12)),
        ("Sin camillas libres, demanda media", entrada(0, 2, 8, 2, 2, 3, 3, 5, ocupadas=12)),
    ]


def main() -> None:
    parametros = saturacion.parametros_por_defecto()
    pesos = ", ".join(f"{nivel.upper()}={peso:g}" for nivel, peso in parametros.pesos.items())

    print(f"Perfil de pesos: {parametros.perfil_pesos} ({pesos})")
    print(
        "Umbrales: amarilla "
        f"{parametros.umbral_amarilla} | naranja {parametros.umbral_naranja} | "
        f"roja {parametros.umbral_roja}\n"
    )

    for nombre, entrada in escenarios():
        resultado = saturacion.calcular_saturacion(entrada, parametros)
        print(f"{nombre}")
        print(
            f"  pacientes={entrada.pacientes_total} carga={resultado.carga:g} "
            f"indice={resultado.indice:g} alerta={resultado.alerta} "
            f"limitante={resultado.recurso_limitante}"
        )
        print(
            f"  razones -> medicos={resultado.r_medicos:g} "
            f"enfermeria={resultado.r_enfermeria:g} camillas={resultado.r_camillas:g}\n"
        )


if __name__ == "__main__":
    main()
