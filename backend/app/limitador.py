"""Limite de intentos de login: evita fuerza bruta sin afectar el uso normal.

Un solo proceso, memoria local: correcto para el piloto (un PC, un API). Si algun dia
el API corre en varios procesos o maquinas a la vez, este limitador en memoria deja de
alcanzar a todos los procesos por igual y conviene moverlo a un backend compartido
(Redis) segun la propia documentacion de slowapi.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
