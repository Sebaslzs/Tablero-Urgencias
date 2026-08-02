"""Autenticacion del formulario interno.

Hash PBKDF2-SHA256 de la libreria estandar para no depender de binarios externos en
el PC del piloto. El tablero publico no pasa por aqui: es de solo lectura y abierto.
"""

import hashlib
import hmac
import os
from datetime import datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import configuracion
from .db import obtener_sesion
from .models import Usuario
from .schemas import UsuarioActual

ITERACIONES = 240_000
esquema_bearer = HTTPBearer(auto_error=False)


def generar_hash(clave: str) -> str:
    sal = os.urandom(16)
    derivada = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, ITERACIONES)
    return f"pbkdf2_sha256${ITERACIONES}${sal.hex()}${derivada.hex()}"


def verificar_clave(clave: str, clave_hash: str) -> bool:
    try:
        algoritmo, iteraciones, sal_hex, esperado_hex = clave_hash.split("$")
    except ValueError:
        return False
    if algoritmo != "pbkdf2_sha256":
        return False
    derivada = hashlib.pbkdf2_hmac(
        "sha256", clave.encode(), bytes.fromhex(sal_hex), int(iteraciones)
    )
    return hmac.compare_digest(derivada.hex(), esperado_hex)


def crear_token(usuario: Usuario) -> str:
    expira = datetime.now() + timedelta(hours=configuracion.jwt_horas_vigencia)
    carga = {"sub": usuario.usuario, "nombre": usuario.nombre, "exp": expira}
    return jwt.encode(carga, configuracion.jwt_secreto, algorithm=configuracion.jwt_algoritmo)


def autenticar(sesion: Session, usuario: str, clave: str) -> Usuario | None:
    encontrado = sesion.scalar(select(Usuario).where(Usuario.usuario == usuario))
    if encontrado is None or not encontrado.activo:
        return None
    if not verificar_clave(clave, encontrado.clave_hash):
        return None
    return encontrado


def usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
    sesion: Session = Depends(obtener_sesion),
) -> UsuarioActual:
    no_autorizado = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Sesion no valida o expirada",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credenciales is None:
        raise no_autorizado

    try:
        carga = jwt.decode(
            credenciales.credentials,
            configuracion.jwt_secreto,
            algorithms=[configuracion.jwt_algoritmo],
        )
    except jwt.PyJWTError:
        raise no_autorizado from None

    nombre_usuario = carga.get("sub")
    if not nombre_usuario:
        raise no_autorizado

    encontrado = sesion.scalar(select(Usuario).where(Usuario.usuario == nombre_usuario))
    if encontrado is None or not encontrado.activo:
        raise no_autorizado

    return UsuarioActual(usuario=encontrado.usuario, nombre=encontrado.nombre)
