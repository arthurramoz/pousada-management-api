from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from threading import Barrier

import pytest

from app.controllers.hospede_controller import HospedeController
from app.controllers.quarto_controller import QuartoController
from app.controllers.reserva_controller import ReservaController
from app.data.repositorio_json import RepositorioJson
from app.models.excecoes import ConflitoError, NaoEncontradoError


@pytest.fixture
def controllers(tmp_path: Path) -> tuple[QuartoController, HospedeController, ReservaController]:
    repositorio_reservas = RepositorioJson(tmp_path / "reservas.json")
    quartos = QuartoController(
        RepositorioJson(tmp_path / "quartos.json"), repositorio_reservas
    )
    hospedes = HospedeController(
        RepositorioJson(tmp_path / "hospedes.json"), repositorio_reservas
    )
    return quartos, hospedes, ReservaController(repositorio_reservas, quartos, hospedes)


def test_preserva_quarto_e_hospede_enquanto_houver_reserva(
    controllers: tuple[QuartoController, HospedeController, ReservaController],
) -> None:
    quartos, hospedes, reservas = controllers
    quartos.cadastrar(7, "suite")
    hospede = hospedes.cadastrar("Ana")
    reserva = reservas.criar(7, hospede.id, date(2026, 12, 4), date(2026, 12, 6), 4)

    with pytest.raises(ConflitoError, match="quarto"):
        quartos.excluir(7)
    with pytest.raises(ConflitoError, match="vinculadas"):
        hospedes.excluir(hospede.id)

    persistida = reservas.buscar(reserva.id)
    assert persistida.reserva.quarto.numero == 7
    assert persistida.reserva.hospede.nome == "Ana"

    reservas.excluir(reserva.id)
    quartos.excluir(7)
    hospedes.excluir(hospede.id)

    with pytest.raises(NaoEncontradoError):
        quartos.buscar(7)
    with pytest.raises(NaoEncontradoError):
        hospedes.buscar(hospede.id)


def test_criacao_de_reserva_e_exclusao_de_quarto_nao_deixam_vinculo_invalido(
    controllers: tuple[QuartoController, HospedeController, ReservaController],
) -> None:
    quartos, hospedes, reservas = controllers
    quartos.cadastrar(7, "standard")
    hospede = hospedes.cadastrar("Ana")
    inicio = Barrier(2, timeout=5)

    def criar_reserva() -> bool:
        inicio.wait()
        try:
            reservas.criar(7, hospede.id, date(2026, 12, 4), date(2026, 12, 6), 1)
        except NaoEncontradoError:
            return False
        return True

    def excluir_quarto() -> bool:
        inicio.wait()
        try:
            quartos.excluir(7)
        except ConflitoError:
            return False
        return True

    with ThreadPoolExecutor(max_workers=2) as executor:
        criacao = executor.submit(criar_reserva)
        exclusao = executor.submit(excluir_quarto)
        criada = criacao.result()
        excluido = exclusao.result()

    assert criada != excluido
    assert len(reservas.listar()) == int(criada)
