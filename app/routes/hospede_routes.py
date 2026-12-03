from fastapi import APIRouter, Depends, status

from app.controllers.hospede_controller import HospedeController
from app.routes.dependencias import obter_hospede_controller
from app.routes.schemas import HospedeEntrada, HospedeResposta


router = APIRouter(prefix="/hospedes", tags=["Hóspedes"])


@router.post(
    "",
    response_model=HospedeResposta,
    status_code=status.HTTP_201_CREATED,
)
def cadastrar_hospede(
    dados: HospedeEntrada,
    controller: HospedeController = Depends(obter_hospede_controller),
) -> HospedeResposta:
    hospede = controller.cadastrar(
        nome=dados.nome,
        email=dados.email,
        telefone=dados.telefone,
    )
    return HospedeResposta.de_cadastrado(hospede)


@router.get("/{hospede_id}", response_model=HospedeResposta)
def buscar_hospede(
    hospede_id: int,
    controller: HospedeController = Depends(obter_hospede_controller),
) -> HospedeResposta:
    return HospedeResposta.de_cadastrado(controller.buscar(hospede_id))
