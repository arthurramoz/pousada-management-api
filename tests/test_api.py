import json
import socket
from collections.abc import Iterator
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
from time import monotonic, sleep
from typing import Any

import pytest
import uvicorn

from app.data.repositorio import Registro
from main import criar_app


@contextmanager
def servidor_api(diretorio_dados: Path) -> Iterator[int]:
    app = criar_app(diretorio_dados)
    servidor = uvicorn.Server(uvicorn.Config(app, log_level="error"))

    with socket.socket() as ouvinte:
        ouvinte.bind(("127.0.0.1", 0))
        porta = ouvinte.getsockname()[1]
        processo = Thread(
            target=servidor.run, kwargs={"sockets": [ouvinte]}, daemon=True
        )
        processo.start()
        try:
            limite = monotonic() + 5
            while not servidor.started:
                if not processo.is_alive() or monotonic() >= limite:
                    raise RuntimeError("O servidor de testes não iniciou.")
                sleep(0.01)

            yield porta
        finally:
            servidor.should_exit = True
            processo.join(timeout=5)
            if processo.is_alive():
                raise RuntimeError("O servidor de testes não encerrou.")


@pytest.fixture
def porta_api(tmp_path: Path) -> Iterator[int]:
    with servidor_api(tmp_path) as porta:
        yield porta


def requisitar(
    porta: int, metodo: str, rota: str, dados: Registro | None = None
) -> tuple[int, Any]:
    corpo = json.dumps(dados).encode("utf-8") if dados is not None else None
    conexao = HTTPConnection("127.0.0.1", porta, timeout=5)
    try:
        conexao.request(metodo, rota, corpo, {"Content-Type": "application/json"})
        resposta = conexao.getresponse()
        conteudo = resposta.read()
        return resposta.status, json.loads(conteudo) if conteudo else None
    finally:
        conexao.close()


def cadastrar_quarto_e_hospede(porta: int, tipo: str = "suite") -> Registro:
    codigo, _ = requisitar(porta, "POST", "/quartos", {"numero": 7, "tipo": tipo})
    assert codigo == 201
    codigo, hospede = requisitar(porta, "POST", "/hospedes", {"nome": "Ana"})
    assert codigo == 201

    return {
        "quarto_numero": 7,
        "hospede_id": hospede["id"],
        "data_entrada": "2026-12-04",
        "data_saida": "2026-12-06",
        "quantidade_hospedes": 2,
    }


def test_crud_de_quartos_e_filtro_por_categoria(porta_api: int) -> None:
    porta = porta_api
    assert requisitar(porta, "GET", "/quartos") == (200, [])

    dados: Registro = {"numero": 7, "tipo": "standard"}
    codigo, quarto = requisitar(porta, "POST", "/quartos", dados)
    assert codigo == 201
    assert quarto["valor_diaria"] == "150.00"
    assert quarto["capacidade_maxima"] == 2
    assert requisitar(porta, "POST", "/quartos", dados)[0] == 409
    assert requisitar(porta, "POST", "/quartos", {"numero": 8, "tipo": "luxo"})[0] == 201
    assert requisitar(porta, "GET", "/quartos?tipo=standard") == (200, [quarto])
    assert requisitar(porta, "GET", "/quartos/7") == (200, quarto)

    codigo, atualizado = requisitar(porta, "PATCH", "/quartos/7", {"disponivel": False})
    assert codigo == 200
    assert atualizado["disponivel"] is False
    assert requisitar(porta, "DELETE", "/quartos/7") == (204, None)
    assert requisitar(porta, "GET", "/quartos/7")[0] == 404
    assert requisitar(porta, "POST", "/quartos", {"numero": True, "tipo": "standard"})[0] == 422
    assert requisitar(porta, "GET", "/quartos?tipo=invalido")[0] == 422


def test_cadastra_e_consulta_hospede(porta_api: int) -> None:
    codigo, hospede = requisitar(porta_api, "POST", "/hospedes", {"nome": " Ana "})
    assert codigo == 201
    assert hospede["nome"] == "Ana"
    assert requisitar(porta_api, "GET", f"/hospedes/{hospede['id']}") == (200, hospede)
    assert requisitar(porta_api, "GET", "/hospedes/100")[0] == 404
    assert requisitar(porta_api, "POST", "/hospedes", {"nome": " "})[0] == 422


def test_cria_reserva_calcula_valor_e_protege_quarto_vinculado(porta_api: int) -> None:
    porta = porta_api
    dados = cadastrar_quarto_e_hospede(porta)

    codigo, reserva = requisitar(porta, "POST", "/reservas", dados)
    assert codigo == 201
    assert reserva["quantidade_diarias"] == 2
    assert reserva["valor_total"] == "880.00"
    rota = f"/reservas/{reserva['id']}"
    assert requisitar(porta, "GET", rota) == (200, reserva)

    codigo, calculo = requisitar(porta, "GET", f"{rota}/calculo")
    assert codigo == 200
    assert calculo["valor_total"] == "880.00"
    assert calculo["reserva_id"] == reserva["id"]
    assert requisitar(porta, "POST", "/reservas", dados | {"data_entrada": "2026-12-05"})[0] == 409
    assert requisitar(porta, "DELETE", "/quartos/7")[0] == 409
    assert requisitar(porta, "GET", rota) == (200, reserva)

    periodo_consecutivo = dados | {"data_entrada": "2026-12-06", "data_saida": "2026-12-08"}
    assert requisitar(porta, "POST", "/reservas", periodo_consecutivo)[0] == 201


def test_reserva_valida_referencias_periodo_capacidade_e_disponibilidade(porta_api: int) -> None:
    porta = porta_api
    dados = cadastrar_quarto_e_hospede(porta, tipo="standard")

    assert requisitar(porta, "POST", "/reservas", dados | {"hospede_id": 99})[0] == 404
    assert requisitar(porta, "POST", "/reservas", dados | {"quarto_numero": 99})[0] == 404
    assert requisitar(porta, "POST", "/reservas", dados | {"data_saida": "2026-12-04"})[0] == 422
    assert requisitar(porta, "POST", "/reservas", dados | {"quantidade_hospedes": 3})[0] == 422
    assert requisitar(porta, "POST", "/reservas", dados | {"quantidade_hospedes": True})[0] == 422
    assert requisitar(porta, "GET", "/reservas/99/calculo")[0] == 404

    assert requisitar(porta, "PATCH", "/quartos/7", {"disponivel": False})[0] == 200
    assert requisitar(porta, "POST", "/reservas", dados)[0] == 409


def test_api_preserva_dados_ao_reiniciar(tmp_path: Path) -> None:
    with servidor_api(tmp_path) as porta:
        dados = cadastrar_quarto_e_hospede(porta)
        codigo, reserva = requisitar(porta, "POST", "/reservas", dados)
        assert codigo == 201
        rota = f"/reservas/{reserva['id']}"

    with servidor_api(tmp_path) as porta:
        assert requisitar(porta, "GET", rota) == (200, reserva)


def test_openapi_documenta_dez_operacoes(porta_api: int) -> None:
    codigo, openapi = requisitar(porta_api, "GET", "/openapi.json")

    assert codigo == 200
    assert sum(len(operacoes) for operacoes in openapi["paths"].values()) == 10
