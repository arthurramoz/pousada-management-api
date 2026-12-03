from abc import ABC, abstractmethod
from decimal import Decimal

from app.models.excecoes import DadoInvalidoError


class Quarto(ABC):
    """Classe abstrata que representa um quarto da pousada."""

    def __init__(
        self,
        numero: int,
        valor_diaria: Decimal,
        capacidade_maxima: int,
        disponivel: bool = True,
    ) -> None:
        if isinstance(numero, bool) or not isinstance(numero, int) or numero <= 0:
            raise DadoInvalidoError("O número do quarto deve ser um inteiro positivo.")

        self._numero = numero
        self.valor_diaria = valor_diaria
        self.capacidade_maxima = capacidade_maxima
        self.disponivel = disponivel

    @property
    def numero(self) -> int:
        return self._numero

    @property
    def tipo(self) -> str:
        return self.__class__.__name__.lower()

    @property
    def valor_diaria(self) -> Decimal:
        return self._valor_diaria

    @valor_diaria.setter
    def valor_diaria(self, valor: Decimal) -> None:
        if not isinstance(valor, Decimal) or not valor.is_finite() or valor <= Decimal("0"):
            raise DadoInvalidoError("O valor da diária deve ser um Decimal positivo.")
        self._valor_diaria = valor

    @property
    def capacidade_maxima(self) -> int:
        return self._capacidade_maxima

    @capacidade_maxima.setter
    def capacidade_maxima(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
            raise DadoInvalidoError("A capacidade máxima deve ser um inteiro positivo.")
        self._capacidade_maxima = valor

    @property
    def disponivel(self) -> bool:
        return self._disponivel

    @disponivel.setter
    def disponivel(self, valor: bool) -> None:
        if not isinstance(valor, bool):
            raise DadoInvalidoError("A disponibilidade do quarto deve ser um valor booleano.")
        self._disponivel = valor

    @staticmethod
    def _validar_diarias(diarias: int) -> None:
        if isinstance(diarias, bool) or not isinstance(diarias, int) or diarias <= 0:
            raise DadoInvalidoError("A quantidade de diárias deve ser um inteiro positivo.")

    @abstractmethod
    def calcular_hospedagem(self, diarias: int) -> Decimal:
        """Calcula o valor total da hospedagem para a quantidade de diárias."""


class Standard(Quarto):
    """Quarto da categoria Standard."""

    VALOR_DIARIA = Decimal("150.00")
    CAPACIDADE_MAXIMA = 2

    def __init__(self, numero: int, disponivel: bool = True) -> None:
        super().__init__(
            numero=numero,
            valor_diaria=self.VALOR_DIARIA,
            capacidade_maxima=self.CAPACIDADE_MAXIMA,
            disponivel=disponivel,
        )

    def calcular_hospedagem(self, diarias: int) -> Decimal:
        self._validar_diarias(diarias)
        return (self.valor_diaria * diarias).quantize(Decimal("0.01"))


class Luxo(Quarto):
    """Quarto da categoria Luxo."""

    VALOR_DIARIA = Decimal("250.00")
    CAPACIDADE_MAXIMA = 3

    def __init__(self, numero: int, disponivel: bool = True) -> None:
        super().__init__(
            numero=numero,
            valor_diaria=self.VALOR_DIARIA,
            capacidade_maxima=self.CAPACIDADE_MAXIMA,
            disponivel=disponivel,
        )

    def calcular_hospedagem(self, diarias: int) -> Decimal:
        self._validar_diarias(diarias)
        return (self.valor_diaria * diarias).quantize(Decimal("0.01"))


class Suite(Quarto):
    """Quarto da categoria Suíte, com taxa de serviço de 10%."""

    VALOR_DIARIA = Decimal("400.00")
    CAPACIDADE_MAXIMA = 4
    TAXA_SERVICO = Decimal("0.10")

    def __init__(self, numero: int, disponivel: bool = True) -> None:
        super().__init__(
            numero=numero,
            valor_diaria=self.VALOR_DIARIA,
            capacidade_maxima=self.CAPACIDADE_MAXIMA,
            disponivel=disponivel,
        )

    def calcular_hospedagem(self, diarias: int) -> Decimal:
        self._validar_diarias(diarias)
        subtotal = self.valor_diaria * diarias
        total = subtotal * (Decimal("1") + self.TAXA_SERVICO)
        return total.quantize(Decimal("0.01"))
