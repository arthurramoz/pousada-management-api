from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from app.models.excecoes import DadoInvalidoError
from app.models.hospede import Hospede
from app.models.quarto import Quarto


class Reserva:
    """Representa uma reserva associando um quarto e um hóspede em um período."""

    def __init__(
        self,
        quarto: Quarto,
        hospede: Hospede,
        data_entrada: date,
        data_saida: date,
        quantidade_hospedes: int,
    ) -> None:
        self._validar_quarto(quarto)
        self._quarto = quarto
        self.hospede = hospede
        self._validar_periodo(data_entrada, data_saida)
        self._data_entrada = data_entrada
        self._data_saida = data_saida
        self.quantidade_hospedes = quantidade_hospedes

    @staticmethod
    def _validar_quarto(valor: Quarto) -> None:
        if not isinstance(valor, Quarto):
            raise DadoInvalidoError("A reserva deve receber uma instância válida de Quarto.")

    @staticmethod
    def _validar_data(valor: date, nome_campo: str) -> None:
        if not isinstance(valor, date) or isinstance(valor, datetime):
            raise DadoInvalidoError(f"A {nome_campo} deve ser uma data válida.")

    def _validar_periodo(self, data_entrada: date, data_saida: date) -> None:
        self._validar_data(data_entrada, "data de entrada")
        self._validar_data(data_saida, "data de saída")
        if data_saida <= data_entrada:
            raise DadoInvalidoError("A data de saída deve ser posterior à data de entrada.")

    def _validar_capacidade(self, quantidade: int, quarto: Quarto) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise DadoInvalidoError("A quantidade de hóspedes deve ser um inteiro positivo.")
        if quantidade > quarto.capacidade_maxima:
            raise DadoInvalidoError(
                f"A quantidade de hóspedes ({quantidade}) excede a capacidade máxima do quarto ({quarto.capacidade_maxima})."
            )

    @property
    def quarto(self) -> Quarto:
        return self._quarto

    @quarto.setter
    def quarto(self, valor: Quarto) -> None:
        self._validar_quarto(valor)
        self._validar_capacidade(self._quantidade_hospedes, valor)
        self._quarto = valor

    @property
    def hospede(self) -> Hospede:
        return self._hospede

    @hospede.setter
    def hospede(self, valor: Hospede) -> None:
        if not isinstance(valor, Hospede):
            raise DadoInvalidoError("A reserva deve receber uma instância válida de Hospede.")
        self._hospede = valor

    @property
    def data_entrada(self) -> date:
        return self._data_entrada

    @data_entrada.setter
    def data_entrada(self, valor: date) -> None:
        self._validar_periodo(valor, self._data_saida)
        self._data_entrada = valor

    @property
    def data_saida(self) -> date:
        return self._data_saida

    @data_saida.setter
    def data_saida(self, valor: date) -> None:
        self._validar_periodo(self._data_entrada, valor)
        self._data_saida = valor

    @property
    def quantidade_hospedes(self) -> int:
        return self._quantidade_hospedes

    @quantidade_hospedes.setter
    def quantidade_hospedes(self, valor: int) -> None:
        self._validar_capacidade(valor, self._quarto)
        self._quantidade_hospedes = valor

    def alterar_periodo(self, data_entrada: date, data_saida: date) -> None:
        """Atualiza as datas de entrada e saída preservando a validação do período."""
        self._validar_periodo(data_entrada, data_saida)
        self._data_entrada = data_entrada
        self._data_saida = data_saida

    @property
    def quantidade_diarias(self) -> int:
        return (self._data_saida - self._data_entrada).days

    def calcular_valor(self) -> Decimal:
        """Calcula o valor total da reserva delegando o cálculo ao quarto."""
        return self._quarto.calcular_hospedagem(self.quantidade_diarias)

    def sobrepoe(self, outra_reserva: Reserva) -> bool:
        """Verifica se esta reserva sobrepõe outra reserva no mesmo quarto."""
        if not isinstance(outra_reserva, Reserva):
            raise DadoInvalidoError("A comparação deve ser feita com uma instância de Reserva.")
        if self._quarto.numero != outra_reserva.quarto.numero:
            return False
        return (
            self._data_entrada < outra_reserva.data_saida
            and outra_reserva.data_entrada < self._data_saida
        )
