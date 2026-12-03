from decimal import Decimal

import pytest

from app.models.quarto import Luxo, Quarto, Standard, Suite


def test_quarto_abstrato_nao_pode_ser_instanciado() -> None:
    with pytest.raises(TypeError, match="abstract"):
        Quarto(1, Decimal("150.00"), 2)


@pytest.mark.parametrize(
    ("categoria", "valor_diaria"),
    [
        (Standard, Decimal("150.00")),
        (Luxo, Decimal("250.00")),
        (Suite, Decimal("400.00")),
    ],
)
def test_rn01_valor_da_diaria(
    categoria: type[Quarto], valor_diaria: Decimal
) -> None:
    assert categoria(1).valor_diaria == valor_diaria


def test_rn02_suite_aplica_taxa_de_servico_a_todas_as_diarias() -> None:
    assert Suite(1).calcular_hospedagem(2) == Decimal("880.00")


@pytest.mark.parametrize("categoria", [Standard, Luxo, Suite])
def test_diaria_e_capacidade_sao_somente_leitura(categoria: type[Quarto]) -> None:
    quarto = categoria(1)

    with pytest.raises(AttributeError):
        setattr(quarto, "valor_diaria", Decimal("1.00"))
    with pytest.raises(AttributeError):
        setattr(quarto, "capacidade_maxima", 10)
