import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from .config import DIR_FRONTEND_BUILD, SECRETOS_POR_DEFECTO, configuracion
from .db import crear_tablas
from .limitador import limiter
from .routers import admin, autenticacion, publico

logger = logging.getLogger("tablero_urgencias")


def _advertir_si_hay_secretos_por_defecto() -> None:
    """Avisa fuerte en el log si el piloto sigue con secretos de ejemplo.

    No impide arrancar: el piloto de un solo PC dentro de la red del hospital puede
    seguir operando con esto pendiente, pero hay que cambiarlo antes de exponer el
    tablero mas alla de esa red (ver PLAN-WEB-Y-AVISOS.md).
    """
    pendientes = [nombre for nombre, valor in SECRETOS_POR_DEFECTO if valor]
    if not pendientes:
        return
    logger.warning(
        "=" * 70 + "\n"
        "ATENCION: %s sigue(n) en su valor por defecto.\n"
        "Cambiar las variables de entorno correspondientes antes de operar con\n"
        "personal real o de exponer el tablero fuera de la red del hospital.\n" + "=" * 70,
        " y ".join(pendientes),
    )


@asynccontextmanager
async def ciclo_vida(_: FastAPI) -> AsyncIterator[None]:
    crear_tablas()
    _advertir_si_hay_secretos_por_defecto()
    yield


app = FastAPI(
    title="Tablero de Urgencias HSRG",
    description=(
        "Piloto V1: captura manual del estado de urgencias, indice de saturacion "
        "ponderado por triaje y tablero publico."
    ),
    version="1.0.0",
    lifespan=ciclo_vida,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origen.strip() for origen in configuracion.origenes_permitidos],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(autenticacion.router)
app.include_router(admin.router)
app.include_router(publico.router)


@app.get("/api/salud", tags=["operacion"])
def salud() -> dict[str, str]:
    return {"estado": "ok"}


# Si existe el build de React, el piloto puede correr en un solo proceso.
if (DIR_FRONTEND_BUILD / "index.html").is_file():
    if (DIR_FRONTEND_BUILD / "assets").is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=DIR_FRONTEND_BUILD / "assets"),
            name="assets",
        )

    RAIZ_BUILD = DIR_FRONTEND_BUILD.resolve()

    @app.get("/{ruta_spa:path}", include_in_schema=False)
    def servir_spa(ruta_spa: str) -> FileResponse:
        archivo = (RAIZ_BUILD / ruta_spa).resolve()
        # Sin esta comprobacion, una ruta con ".." serviria archivos de fuera del build.
        dentro_del_build = archivo == RAIZ_BUILD or RAIZ_BUILD in archivo.parents
        if ruta_spa and dentro_del_build and archivo.is_file():
            return FileResponse(archivo)
        return FileResponse(RAIZ_BUILD / "index.html")
