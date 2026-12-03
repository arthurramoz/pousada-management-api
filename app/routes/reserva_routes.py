from fastapi import APIRouter, Depends, status

from app.controllers.reserva_controller import ReservaController
from app.routes.dependencias import obter_reserva_controller
from app.routes.schemas import CalculoReservaResposta, ReservaEntrada, ReservaResposta


router = APIRouter(prefix="/reservas", tags=["Reservas"])


@router.post(
    "",
    response_model=ReservaResposta,
    status_code=status.HTTP_201_CREATED,
)
def criar_reserva(
    dados: ReservaEntrada,
    controller: ReservaController = Depends(obter_reserva_controller),
) -> ReservaResposta:
    reserva = controller.criar(
        quarto_numero=dados.quarto_numero,
        hospede_id=dados.hospede_id,
        data_entrada=dados.data_entrada,
        data_saida=dados.data_saida,
        quantidade_hospedes=dados.quantidade_hospedes,
    )
    return ReservaResposta.de_cadastrada(reserva)


@router.get("/{reserva_id}", response_model=ReservaResposta)
def buscar_reserva(
    reserva_id: int,
    controller: ReservaController = Depends(obter_reserva_controller),
) -> ReservaResposta:
    return ReservaResposta.de_cadastrada(controller.buscar(reserva_id))


@router.get("/{reserva_id}/calculo", response_model=CalculoReservaResposta)
def calcular_valor_reserva(
    reserva_id: int,
    controller: ReservaController = Depends(obter_reserva_controller),
) -> CalculoReservaResposta:
    return CalculoReservaResposta.de_cadastrada(controller.buscar(reserva_id))
