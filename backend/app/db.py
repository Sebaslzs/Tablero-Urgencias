from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import configuracion


class Base(DeclarativeBase):
    pass


motor = create_engine(
    configuracion.url_base_datos,
    connect_args={"check_same_thread": False},
)

SesionLocal = sessionmaker(bind=motor, autoflush=False, expire_on_commit=False)


def crear_tablas() -> None:
    from . import models  # noqa: F401  registra los modelos antes de create_all

    Base.metadata.create_all(bind=motor)


def obtener_sesion() -> Iterator[Session]:
    sesion = SesionLocal()
    try:
        yield sesion
    finally:
        sesion.close()
