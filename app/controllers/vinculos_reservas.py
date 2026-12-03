from threading import Lock
from typing import Literal

from app.data.repositorio import Repositorio

# Coordena a criação de reservas e a exclusão das entidades vinculadas no mesmo processo.
bloqueio_reservas = Lock()


def tem_reserva_vinculada(
    repositorio: Repositorio,
    campo: Literal["quarto_numero", "hospede_id"],
    identificador: int,
) -> bool:
    return any(
        reserva.get(campo) == identificador
        for reserva in repositorio.listar().values()
    )
