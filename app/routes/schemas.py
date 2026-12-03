from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.controllers.hospede_controller import HospedeCadastrado
from app.controllers.reserva_controller import ReservaCadastrada
from app.models.quarto import Quarto

CategoriaQuarto = Literal["standard", "luxo", "suite"]


class QuartoEntrada(BaseModel):
    """Dados recebidos para o cadastro de um quarto."""

    model_config = ConfigDict(extra="forbid")

    numero: int = Field(strict=True, gt=0, description="Número identificador do quarto.")
    tipo: CategoriaQuarto = Field(
        description="Categoria do quarto (standard, luxo ou suite)."
    )
    disponivel: bool = Field(
        default=True,
        description="Indica se o quarto está disponível para reservas.",
    )

    @field_validator("tipo", mode="before")
    @classmethod
    def normalizar_tipo(cls, valor: object) -> object:
        if isinstance(valor, str):
            return valor.strip().lower()
        return valor


class QuartoDisponibilidadeEntrada(BaseModel):
    """Dados recebidos para atualizar a disponibilidade de um quarto."""

    model_config = ConfigDict(extra="forbid")

    disponivel: bool = Field(description="Nova disponibilidade do quarto.")


class QuartoResposta(BaseModel):
    """Representação de saída de um quarto, incluindo campos definidos pelo modelo."""

    numero: int
    tipo: CategoriaQuarto
    valor_diaria: Decimal
    capacidade_maxima: int
    disponivel: bool

    @classmethod
    def de_modelo(cls, quarto: Quarto) -> "QuartoResposta":
        return cls(
            numero=quarto.numero,
            tipo=quarto.tipo,  # type: ignore[arg-type]
            valor_diaria=quarto.valor_diaria,
            capacidade_maxima=quarto.capacidade_maxima,
            disponivel=quarto.disponivel,
        )


class HospedeEntrada(BaseModel):
    """Dados recebidos para o cadastro de um hóspede."""

    model_config = ConfigDict(extra="forbid")

    nome: str = Field(description="Nome completo do hóspede.")
    email: str | None = Field(default=None, description="E-mail de contato (opcional).")
    telefone: str | None = Field(
        default=None,
        description="Telefone de contato (opcional).",
    )


class HospedeResposta(BaseModel):
    """Representação de saída de um hóspede cadastrado."""

    id: int
    nome: str
    email: str | None = None
    telefone: str | None = None

    @classmethod
    def de_cadastrado(cls, item: HospedeCadastrado) -> "HospedeResposta":
        return cls(
            id=item.id,
            nome=item.hospede.nome,
            email=item.hospede.email,
            telefone=item.hospede.telefone,
        )


class ReservaEntrada(BaseModel):
    """Dados recebidos para a criação de uma reserva."""

    model_config = ConfigDict(extra="forbid")

    quarto_numero: int = Field(strict=True, gt=0, description="Número do quarto reservado.")
    hospede_id: int = Field(strict=True, gt=0, description="Identificador do hóspede.")
    data_entrada: date = Field(description="Data de entrada no formato YYYY-MM-DD.")
    data_saida: date = Field(description="Data de saída no formato YYYY-MM-DD.")
    quantidade_hospedes: int = Field(strict=True, description="Quantidade de hóspedes da reserva.")


class ReservaResposta(BaseModel):
    """Representação de saída de uma reserva com diárias e valor total calculados."""

    id: int
    quarto_numero: int
    quarto_tipo: CategoriaQuarto
    hospede_id: int
    hospede_nome: str
    data_entrada: date
    data_saida: date
    quantidade_hospedes: int
    quantidade_diarias: int
    valor_total: Decimal

    @classmethod
    def de_cadastrada(cls, item: ReservaCadastrada) -> "ReservaResposta":
        reserva = item.reserva
        return cls(
            id=item.id,
            quarto_numero=reserva.quarto.numero,
            quarto_tipo=reserva.quarto.tipo,  # type: ignore[arg-type]
            hospede_id=item.hospede_id,
            hospede_nome=reserva.hospede.nome,
            data_entrada=reserva.data_entrada,
            data_saida=reserva.data_saida,
            quantidade_hospedes=reserva.quantidade_hospedes,
            quantidade_diarias=reserva.quantidade_diarias,
            valor_total=reserva.calcular_valor(),
        )


class CalculoReservaResposta(BaseModel):
    """Representação de saída do cálculo do valor total de uma reserva."""

    reserva_id: int
    quarto_numero: int
    quarto_tipo: CategoriaQuarto
    quantidade_diarias: int
    valor_total: Decimal

    @classmethod
    def de_cadastrada(cls, item: ReservaCadastrada) -> "CalculoReservaResposta":
        reserva = item.reserva
        return cls(
            reserva_id=item.id,
            quarto_numero=reserva.quarto.numero,
            quarto_tipo=reserva.quarto.tipo,  # type: ignore[arg-type]
            quantidade_diarias=reserva.quantidade_diarias,
            valor_total=reserva.calcular_valor(),
        )
