from abc import ABC, abstractmethod
from typing import TypeAlias, Union

ValorJson: TypeAlias = Union[
    None, bool, int, float, str, list["ValorJson"], dict[str, "ValorJson"]
]
Registro: TypeAlias = dict[str, ValorJson]


class Repositorio(ABC):
    """Contrato de armazenamento de registros com identificadores textuais."""

    @abstractmethod
    def listar(self) -> dict[str, Registro]:
        """Retorna os registros indexados por identificador."""

    @abstractmethod
    def buscar(self, identificador: str) -> Registro:
        """Retorna o registro ou lança NaoEncontradoError."""

    @abstractmethod
    def adicionar(self, identificador: str, registro: Registro) -> None:
        """Insere o registro ou lança ConflitoError se o identificador já existir."""

    @abstractmethod
    def atualizar(self, identificador: str, registro: Registro) -> None:
        """Substitui o registro ou lança NaoEncontradoError."""

    @abstractmethod
    def excluir(self, identificador: str) -> None:
        """Remove o registro ou lança NaoEncontradoError."""
