from dataclasses import dataclass
from threading import Lock

from app.controllers.vinculos_reservas import bloqueio_reservas, tem_reserva_vinculada
from app.data.repositorio import Registro, Repositorio
from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.models.hospede import Hospede

_bloqueio_hospedes = Lock()


@dataclass(frozen=True)
class HospedeCadastrado:
    """Agrupa o identificador persistido com a entidade Hospede."""

    id: int
    hospede: Hospede


class HospedeController:
    """Coordena as operações de cadastro e consulta de hóspedes."""

    def __init__(self, repositorio: Repositorio, repositorio_reservas: Repositorio) -> None:
        self._repositorio = repositorio
        self._repositorio_reservas = repositorio_reservas

    def cadastrar(
        self,
        nome: str,
        email: str | None = None,
        telefone: str | None = None,
    ) -> HospedeCadastrado:
        """Cadastra um novo hóspede validando os dados pelo modelo."""
        hospede = Hospede(nome=nome, email=email, telefone=telefone)

        with _bloqueio_hospedes:
            registros = self._repositorio.listar()
            novo_id = self._gerar_proximo_id(registros)
            self._repositorio.adicionar(
                str(novo_id),
                self._serializar(novo_id, hospede),
            )

        return HospedeCadastrado(id=novo_id, hospede=hospede)

    def buscar(self, hospede_id: int) -> HospedeCadastrado:
        """Consulta um hóspede pelo identificador."""
        chave = self._converter_chave(hospede_id)
        try:
            registro = self._repositorio.buscar(chave)
        except NaoEncontradoError:
            raise NaoEncontradoError(f"Hóspede {hospede_id} não encontrado.") from None

        return self._deserializar(hospede_id, registro)

    def listar(self) -> list[HospedeCadastrado]:
        """Lista todos os hóspedes cadastrados ordenados por identificador."""
        registros = self._repositorio.listar()
        hospedes = [
            self._deserializar(int(chave), registro)
            for chave, registro in registros.items()
        ]
        hospedes.sort(key=lambda item: item.id)
        return hospedes

    def excluir(self, hospede_id: int) -> None:
        """Remove um hóspede pelo identificador."""
        chave = self._converter_chave(hospede_id)
        with bloqueio_reservas:
            if tem_reserva_vinculada(self._repositorio_reservas, "hospede_id", hospede_id):
                raise ConflitoError(f"O hóspede {hospede_id} possui reservas vinculadas.")

            try:
                self._repositorio.excluir(chave)
            except NaoEncontradoError:
                raise NaoEncontradoError(f"Hóspede {hospede_id} não encontrado.") from None

    @staticmethod
    def _converter_chave(hospede_id: int) -> str:
        if isinstance(hospede_id, bool) or not isinstance(hospede_id, int) or hospede_id <= 0:
            raise DadoInvalidoError("O identificador do hóspede deve ser um inteiro positivo.")
        return str(hospede_id)

    @staticmethod
    def _gerar_proximo_id(registros: dict[str, Registro]) -> int:
        maior_id = max((int(chave) for chave in registros if chave.isdigit()), default=0)
        return maior_id + 1

    @staticmethod
    def _serializar(hospede_id: int, hospede: Hospede) -> Registro:
        return {
            "id": hospede_id,
            "nome": hospede.nome,
            "email": hospede.email,
            "telefone": hospede.telefone,
        }

    @staticmethod
    def _deserializar(hospede_id: int, registro: Registro) -> HospedeCadastrado:
        nome = registro.get("nome")
        email = registro.get("email")
        telefone = registro.get("telefone")
        if not isinstance(nome, str):
            raise DadoInvalidoError("Registro de hóspede inválido: nome ausente ou inválido.")
        if email is not None and not isinstance(email, str):
            raise DadoInvalidoError("Registro de hóspede inválido: e-mail inválido.")
        if telefone is not None and not isinstance(telefone, str):
            raise DadoInvalidoError("Registro de hóspede inválido: telefone inválido.")
        hospede = Hospede(nome=nome, email=email, telefone=telefone)
        return HospedeCadastrado(id=hospede_id, hospede=hospede)
