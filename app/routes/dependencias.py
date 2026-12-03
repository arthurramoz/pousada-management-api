from pathlib import Path

from fastapi import Depends, Request

from app.controllers.hospede_controller import HospedeController
from app.controllers.quarto_controller import QuartoController
from app.controllers.reserva_controller import ReservaController
from app.data.repositorio_json import RepositorioJson


def _diretorio_dados(request: Request) -> Path:
    return Path(request.app.state.diretorio_dados)


def obter_repositorio_reservas(request: Request) -> RepositorioJson:
    return RepositorioJson(_diretorio_dados(request) / "reservas.json")


def obter_quarto_controller(
    request: Request,
    reservas: RepositorioJson = Depends(obter_repositorio_reservas),
) -> QuartoController:
    quartos = RepositorioJson(_diretorio_dados(request) / "quartos.json")
    return QuartoController(quartos, reservas)


def obter_hospede_controller(
    request: Request,
    reservas: RepositorioJson = Depends(obter_repositorio_reservas),
) -> HospedeController:
    hospedes = RepositorioJson(_diretorio_dados(request) / "hospedes.json")
    return HospedeController(hospedes, reservas)


def obter_reserva_controller(
    reservas: RepositorioJson = Depends(obter_repositorio_reservas),
    quartos: QuartoController = Depends(obter_quarto_controller),
    hospedes: HospedeController = Depends(obter_hospede_controller),
) -> ReservaController:
    return ReservaController(reservas, quartos, hospedes)
