from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.controllers.hospede_controller import HospedeController
from app.controllers.quarto_controller import QuartoController
from app.controllers.vinculos_reservas import bloqueio_reservas
from app.data.repositorio import Registro, Repositorio
from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.models.reserva import Reserva

@dataclass(frozen=True)
class ReservaCadastrada:
    """Agrupa o identificador persistido, o ID do hóspede e a entidade Reserva."""

    id: int
    hospede_id: int
    reserva: Reserva


class ReservaController:
    """Coordena criação, consulta, validação de sobreposição e cálculo de reservas."""

    def __init__(
        self,
        repositorio: Repositorio,
        quarto_controller: QuartoController,
        hospede_controller: HospedeController,
    ) -> None:
        self._repositorio = repositorio
        self._quarto_controller = quarto_controller
        self._hospede_controller = hospede_controller

    def criar(
        self,
        quarto_numero: int,
        hospede_id: int,
        data_entrada: date,
        data_saida: date,
        quantidade_hospedes: int,
    ) -> ReservaCadastrada:
        """Cria uma reserva validando disponibilidade, período, capacidade e sobreposição."""
        with bloqueio_reservas:
            quarto = self._quarto_controller.buscar(quarto_numero)
            if not quarto.disponivel:
                raise ConflitoError(
                    f"O quarto {quarto.numero} não está disponível para reserva."
                )

            hospede_cadastrado = self._hospede_controller.buscar(hospede_id)
            nova_reserva = Reserva(
                quarto=quarto,
                hospede=hospede_cadastrado.hospede,
                data_entrada=data_entrada,
                data_saida=data_saida,
                quantidade_hospedes=quantidade_hospedes,
            )

            registros = self._repositorio.listar()
            for chave, registro in registros.items():
                if registro.get("quarto_numero") != quarto.numero:
                    continue
                existente = self._deserializar(int(chave), registro)
                if nova_reserva.sobrepoe(existente.reserva):
                    raise ConflitoError(
                        f"O quarto {quarto.numero} já possui reserva no período informado."
                    )

            novo_id = self._gerar_proximo_id(registros)
            self._repositorio.adicionar(
                str(novo_id),
                self._serializar(novo_id, hospede_cadastrado.id, nova_reserva),
            )

        return ReservaCadastrada(
            id=novo_id,
            hospede_id=hospede_cadastrado.id,
            reserva=nova_reserva,
        )

    def buscar(self, reserva_id: int) -> ReservaCadastrada:
        """Consulta uma reserva pelo identificador."""
        chave = self._converter_chave(reserva_id)
        try:
            registro = self._repositorio.buscar(chave)
        except NaoEncontradoError:
            raise NaoEncontradoError(f"Reserva {reserva_id} não encontrada.") from None

        return self._deserializar(reserva_id, registro)

    def listar(self) -> list[ReservaCadastrada]:
        """Lista todas as reservas cadastradas ordenadas por identificador."""
        registros = self._repositorio.listar()
        reservas = [
            self._deserializar(int(chave), registro)
            for chave, registro in registros.items()
        ]
        reservas.sort(key=lambda item: item.id)
        return reservas

    def calcular_valor(self, reserva_id: int) -> Decimal:
        """Calcula o valor total de uma reserva usando o cálculo polimórfico do domínio."""
        reserva_cadastrada = self.buscar(reserva_id)
        return reserva_cadastrada.reserva.calcular_valor()

    def excluir(self, reserva_id: int) -> None:
        """Remove uma reserva pelo identificador."""
        chave = self._converter_chave(reserva_id)
        with bloqueio_reservas:
            try:
                self._repositorio.excluir(chave)
            except NaoEncontradoError:
                raise NaoEncontradoError(f"Reserva {reserva_id} não encontrada.") from None

    @staticmethod
    def _converter_chave(reserva_id: int) -> str:
        if isinstance(reserva_id, bool) or not isinstance(reserva_id, int) or reserva_id <= 0:
            raise DadoInvalidoError("O identificador da reserva deve ser um inteiro positivo.")
        return str(reserva_id)

    @staticmethod
    def _gerar_proximo_id(registros: dict[str, Registro]) -> int:
        maior_id = max((int(chave) for chave in registros if chave.isdigit()), default=0)
        return maior_id + 1

    @staticmethod
    def _serializar(
        reserva_id: int,
        hospede_id: int,
        reserva: Reserva,
    ) -> Registro:
        return {
            "id": reserva_id,
            "quarto_numero": reserva.quarto.numero,
            "hospede_id": hospede_id,
            "data_entrada": reserva.data_entrada.isoformat(),
            "data_saida": reserva.data_saida.isoformat(),
            "quantidade_hospedes": reserva.quantidade_hospedes,
        }

    def _deserializar(self, reserva_id: int, registro: Registro) -> ReservaCadastrada:
        quarto_numero = registro.get("quarto_numero")
        hospede_id = registro.get("hospede_id")
        data_entrada_iso = registro.get("data_entrada")
        data_saida_iso = registro.get("data_saida")
        quantidade_hospedes = registro.get("quantidade_hospedes")

        if isinstance(quarto_numero, bool) or not isinstance(quarto_numero, int):
            raise DadoInvalidoError("Registro de reserva inválido: quarto_numero inválido.")
        if isinstance(hospede_id, bool) or not isinstance(hospede_id, int):
            raise DadoInvalidoError("Registro de reserva inválido: hospede_id inválido.")
        if not isinstance(data_entrada_iso, str) or not isinstance(data_saida_iso, str):
            raise DadoInvalidoError("Registro de reserva inválido: datas ausentes ou inválidas.")
        if isinstance(quantidade_hospedes, bool) or not isinstance(quantidade_hospedes, int):
            raise DadoInvalidoError("Registro de reserva inválido: quantidade de hóspedes inválida.")

        quarto = self._quarto_controller.buscar(quarto_numero)
        hospede_cadastrado = self._hospede_controller.buscar(hospede_id)

        try:
            data_entrada = date.fromisoformat(data_entrada_iso)
            data_saida = date.fromisoformat(data_saida_iso)
        except ValueError:
            raise DadoInvalidoError("Registro de reserva inválido: data fora do formato ISO.") from None

        reserva = Reserva(
            quarto=quarto,
            hospede=hospede_cadastrado.hospede,
            data_entrada=data_entrada,
            data_saida=data_saida,
            quantidade_hospedes=quantidade_hospedes,
        )
        return ReservaCadastrada(
            id=reserva_id,
            hospede_id=hospede_cadastrado.id,
            reserva=reserva,
        )
