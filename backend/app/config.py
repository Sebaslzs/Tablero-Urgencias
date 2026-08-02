import os
from pathlib import Path

DIR_BACKEND = Path(__file__).resolve().parent.parent
DIR_DATOS = DIR_BACKEND / "data"
DIR_FRONTEND_BUILD = DIR_BACKEND.parent / "frontend" / "dist"

# Valores de ejemplo del piloto. Sirven para que el proyecto arranque sin configurar
# nada la primera vez, pero no deben quedar activos si el tablero opera con personal
# real o si algun dia queda alcanzable fuera de la red del hospital.
_JWT_SECRETO_DEFECTO = "cambiar-en-produccion-hsrg"
_ADMIN_CLAVE_DEFECTO = "urgencias2026"


class Configuracion:
    def __init__(self) -> None:
        DIR_DATOS.mkdir(parents=True, exist_ok=True)
        ruta_db = os.getenv("TABLERO_DB", str(DIR_DATOS / "urgencias.db"))
        self.url_base_datos = f"sqlite:///{ruta_db}"

        self.jwt_secreto = os.getenv("TABLERO_JWT_SECRETO", _JWT_SECRETO_DEFECTO)
        self.jwt_algoritmo = "HS256"
        self.jwt_horas_vigencia = int(os.getenv("TABLERO_JWT_HORAS", "12"))

        self.admin_usuario = os.getenv("TABLERO_ADMIN_USUARIO", "jefe.urgencias")
        self.admin_clave = os.getenv("TABLERO_ADMIN_CLAVE", _ADMIN_CLAVE_DEFECTO)
        self.admin_nombre = os.getenv("TABLERO_ADMIN_NOMBRE", "Jefe de Urgencias")

        # El tablero se sirve desde Vite en desarrollo y desde /dist en el piloto.
        self.origenes_permitidos = os.getenv(
            "TABLERO_CORS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")


configuracion = Configuracion()

# (nombre de la variable de entorno, si sigue en su valor de ejemplo) — lo usa main.py
# para avisar en el arranque sin impedir que el piloto siga funcionando.
SECRETOS_POR_DEFECTO: list[tuple[str, bool]] = [
    ("TABLERO_JWT_SECRETO", configuracion.jwt_secreto == _JWT_SECRETO_DEFECTO),
    ("TABLERO_ADMIN_CLAVE", configuracion.admin_clave == _ADMIN_CLAVE_DEFECTO),
]
