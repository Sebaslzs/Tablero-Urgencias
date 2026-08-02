"""Inicializa la base del piloto: parametros, usuario del jefe y datos de demostracion.

Uso (desde backend/):
    python -m app.seed              parametros + usuario
    python -m app.seed --demo       agrega 24 h de registros de ejemplo
"""

import argparse
import random
from datetime import datetime, timedelta

from sqlalchemy import select

from .auth import generar_hash
from .config import configuracion
from .db import SesionLocal, crear_tablas
from .models import Registro, Usuario
from .schemas import RegistroCrear
from .services import registros as repo


def asegurar_usuario_admin(sesion) -> None:
    existente = sesion.scalar(
        select(Usuario).where(Usuario.usuario == configuracion.admin_usuario)
    )
    if existente is not None:
        print(f"Usuario '{configuracion.admin_usuario}' ya existe.")
        return

    sesion.add(
        Usuario(
            usuario=configuracion.admin_usuario,
            clave_hash=generar_hash(configuracion.admin_clave),
            nombre=configuracion.admin_nombre,
        )
    )
    sesion.commit()
    print(
        f"Usuario creado: {configuracion.admin_usuario} / {configuracion.admin_clave} "
        "(cambiar con las variables TABLERO_ADMIN_USUARIO y TABLERO_ADMIN_CLAVE)"
    )


def generar_demo(sesion, horas: int = 24, cada_minutos: int = 30) -> None:
    if sesion.scalar(select(Registro).limit(1)) is not None:
        print("Ya hay registros: no se generan datos de demostracion.")
        return

    aleatorio = random.Random(20260729)
    ahora = datetime.now()
    pasos = int(horas * 60 / cada_minutos)

    for paso in range(pasos, -1, -1):
        momento = ahora - timedelta(minutes=paso * cada_minutos)
        hora = momento.hour

        # Curva tipica: pico al final de la tarde, valle de madrugada.
        if 0 <= hora < 6:
            base = 4
        elif 6 <= hora < 11:
            base = 9
        elif 11 <= hora < 17:
            base = 13
        else:
            base = 17

        total = max(1, base + aleatorio.randint(-2, 3))

        # Mezcla cercana a la reportada en hospitales de Medellin.
        t1 = 1 if aleatorio.random() < 0.06 else 0
        t2 = round(total * 0.19) + aleatorio.randint(0, 1)
        t3 = round(total * 0.51)
        t4 = round(total * 0.14)
        t5 = max(0, total - t1 - t2 - t3 - t4)

        de_noche = hora < 7 or hora >= 19
        medicos = 2 if de_noche else 3
        enfermeras = 2 if de_noche else 3
        auxiliares = 3 if de_noche else 5

        camillas_totales = 12
        camillas_ocupadas = min(camillas_totales, max(1, round(total * 0.7)))

        notas = None
        if t1:
            notas = "Paciente en reanimación: el equipo está concentrado en ese caso."

        repo.crear_registro(
            sesion,
            RegistroCrear(
                fecha_hora=momento,
                t1=t1,
                t2=t2,
                t3=t3,
                t4=t4,
                t5=t5,
                medicos=medicos,
                enfermeras=enfermeras,
                auxiliares=auxiliares,
                camillas_totales=camillas_totales,
                camillas_ocupadas=camillas_ocupadas,
                notas=notas,
            ),
            registrado_por="demo",
        )

    print(f"Generados {pasos + 1} registros de demostracion de las ultimas {horas} h.")


def main() -> None:
    analizador = argparse.ArgumentParser(description="Inicializa el piloto del tablero")
    analizador.add_argument("--demo", action="store_true", help="crear datos de ejemplo")
    argumentos = analizador.parse_args()

    crear_tablas()
    sesion = SesionLocal()
    try:
        repo.obtener_parametros(sesion)
        asegurar_usuario_admin(sesion)
        if argumentos.demo:
            generar_demo(sesion)
    finally:
        sesion.close()


if __name__ == "__main__":
    main()
