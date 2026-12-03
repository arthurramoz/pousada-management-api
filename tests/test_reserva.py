from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.models.excecoes import DadoInvalidoError
from app.models.hospede import Hospede
from app.models.quarto import Luxo, Quarto, Standard, Suite
from app.models.reserva import Reserva


@pytest.mark.parametrize(
    ("categoria", "capacidade"), [(Standard, 2), (Luxo, 3), (Suite, 4)]
)
def test_rn03_reserva_respeita_capacidade_do_quarto(
    categoria: type[Quarto], capacidade: int
) -> None:
    quarto = categoria(1)
    hospede = Hospede("Ana")
    entrada = date(2026, 12, 10)
    saida = date(2026, 12, 12)

    reserva = Reserva(quarto, hospede, entrada, saida, capacidade)

    assert quarto.capacidade_maxima == capacidade
    assert reserva.quantidade_hospedes == capacidade
    with pytest.raises(DadoInvalidoError):
        Reserva(quarto, hospede, entrada, saida, capacidade + 1)


@pytest.mark.parametrize(
    ("numero", "dia_entrada", "dia_saida", "sobrepoe"),
    [
        (1, 11, 14, True),
        (1, 9, 13, True),
        (1, 10, 12, True),
        (1, 12, 14, False),
        (1, 8, 10, False),
        (1, 13, 14, False),
        (2, 10, 12, False),
    ],
)
def test_rn04_sobreposicao_de_reservas(
    numero: int, dia_entrada: int, dia_saida: int, sobrepoe: bool
) -> None:
    hospede = Hospede("Ana")
    reserva = Reserva(
        Standard(1), hospede, date(2026, 12, 10), date(2026, 12, 12), 1
    )
    outra = Reserva(
        Standard(numero),
        hospede,
        date(2026, 12, dia_entrada),
        date(2026, 12, dia_saida),
        1,
    )

    assert reserva.sobrepoe(outra) is sobrepoe


@pytest.mark.parametrize("dia_saida", [9, 10])
def test_rn05_data_de_saida_deve_ser_posterior_a_entrada(dia_saida: int) -> None:
    with pytest.raises(DadoInvalidoError, match="posterior"):
        Reserva(
            Standard(1), Hospede("Ana"), date(2026, 12, 10), date(2026, 12, dia_saida), 1
        )


@pytest.mark.parametrize(
    ("categoria", "total"),
    [(Standard, Decimal("300.00")), (Luxo, Decimal("500.00")), (Suite, Decimal("880.00"))],
)
def test_rn06_valor_da_reserva_por_categoria(
    categoria: type[Quarto], total: Decimal
) -> None:
    reserva = Reserva(
        categoria(1), Hospede("Ana"), date(2026, 12, 10), date(2026, 12, 12), 1
    )

    assert reserva.quantidade_diarias == 2
    assert reserva.calcular_valor() == total


def test_rn06_reserva_delega_calculo_ao_quarto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    quarto = Standard(1)
    calcular_hospedagem = Mock(return_value=Decimal("123.45"))
    monkeypatch.setattr(quarto, "calcular_hospedagem", calcular_hospedagem)
    reserva = Reserva(quarto, Hospede("Ana"), date(2026, 12, 10), date(2026, 12, 13), 1)

    assert reserva.calcular_valor() == Decimal("123.45")
    calcular_hospedagem.assert_called_once_with(3)
