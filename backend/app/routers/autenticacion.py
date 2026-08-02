from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from ..auth import autenticar, crear_token, usuario_actual
from ..db import obtener_sesion
from ..limitador import limiter
from ..schemas import RespuestaToken, SolicitudLogin, UsuarioActual

router = APIRouter(prefix="/api/auth", tags=["auth"])

# 5 intentos por minuto por IP: no estorba a quien se equivoca de clave una vez,
# pero frena un ataque de fuerza bruta sostenido contra el unico usuario del piloto.
LIMITE_INTENTOS_LOGIN = "5/minute"


@router.post("/login", response_model=RespuestaToken)
@limiter.limit(LIMITE_INTENTOS_LOGIN)
def login(
    request: Request, datos: SolicitudLogin, sesion: Session = Depends(obtener_sesion)
) -> RespuestaToken:
    usuario = autenticar(sesion, datos.usuario.strip(), datos.clave)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o clave incorrectos",
        )
    return RespuestaToken(
        access_token=crear_token(usuario),
        nombre=usuario.nombre,
        usuario=usuario.usuario,
    )


@router.get("/yo", response_model=UsuarioActual)
def yo(actual: UsuarioActual = Depends(usuario_actual)) -> UsuarioActual:
    return actual
