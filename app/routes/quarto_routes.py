from pathlib import Path

from fastapi import APIRouter, Depends, Query, Request, Response, status

from app.controllers.quarto_controller import QuartoController
from app.data.repositorio_json import RepositorioJson
from app.routes.schemas import (
    QuartoDisponibilidadeEntrada,
    QuartoEntrada,
    QuartoResposta,
)

router = APIRouter(prefix="/quartos", tags=["Quartos"])


def obter_quarto_controller(request: Request) -> QuartoController:
    """Cria o controller de quartos usando o diretório JSON configurado na aplicação."""
    diretorio_dados = Path(getattr(request.app.state, "diretorio_dados", "dados"))
    repositorio = RepositorioJson(diretorio_dados / "quartos.json")
    repositorio_reservas = RepositorioJson(diretorio_dados / "reservas.json")
    return QuartoController(repositorio, repositorio_reservas)


@router.post(
    "",
    response_model=QuartoResposta,
    status_code=status.HTTP_201_CREATED,
)
def cadastrar_quarto(
    dados: QuartoEntrada,
    controller: QuartoController = Depends(obter_quarto_controller),
) -> QuartoResposta:
    quarto = controller.cadastrar(
        numero=dados.numero,
        tipo=dados.tipo,
        disponivel=dados.disponivel,
    )
    return QuartoResposta.de_modelo(quarto)


@router.get("", response_model=list[QuartoResposta])
def listar_quartos(
    tipo: str | None = Query(
        default=None,
        description="Filtra quartos pela categoria (standard, luxo ou suite).",
    ),
    controller: QuartoController = Depends(obter_quarto_controller),
) -> list[QuartoResposta]:
    quartos = controller.listar(tipo=tipo)
    return [QuartoResposta.de_modelo(quarto) for quarto in quartos]


@router.get("/{numero}", response_model=QuartoResposta)
def buscar_quarto(
    numero: int,
    controller: QuartoController = Depends(obter_quarto_controller),
) -> QuartoResposta:
    quarto = controller.buscar(numero)
    return QuartoResposta.de_modelo(quarto)


@router.patch("/{numero}", response_model=QuartoResposta)
def atualizar_disponibilidade_quarto(
    numero: int,
    dados: QuartoDisponibilidadeEntrada,
    controller: QuartoController = Depends(obter_quarto_controller),
) -> QuartoResposta:
    quarto = controller.atualizar_disponibilidade(numero, dados.disponivel)
    return QuartoResposta.de_modelo(quarto)


@router.delete("/{numero}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_quarto(
    numero: int,
    controller: QuartoController = Depends(obter_quarto_controller),
) -> Response:
    controller.excluir(numero)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
