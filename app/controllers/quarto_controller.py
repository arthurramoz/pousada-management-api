from app.controllers.vinculos_reservas import bloqueio_reservas, tem_reserva_vinculada
from app.data.repositorio import Registro, Repositorio
from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.models.quarto import Luxo, Quarto, Standard, Suite

CATEGORIAS_QUARTO: dict[str, type[Quarto]] = {
    "standard": Standard,
    "luxo": Luxo,
    "suite": Suite,
}


class QuartoController:
    """Coordena as operações de gerenciamento de quartos."""

    def __init__(self, repositorio: Repositorio, repositorio_reservas: Repositorio) -> None:
        self._repositorio = repositorio
        self._repositorio_reservas = repositorio_reservas

    def cadastrar(
        self,
        numero: int,
        tipo: str,
        disponivel: bool = True,
    ) -> Quarto:
        """Cadastra um novo quarto validando número, categoria e duplicidade."""
        classe_quarto = self._obter_classe_categoria(tipo)
        quarto = classe_quarto(numero=numero, disponivel=disponivel)

        try:
            self._repositorio.adicionar(str(quarto.numero), self._serializar(quarto))
        except ConflitoError:
            raise ConflitoError(
                f"Já existe um quarto cadastrado com o número {quarto.numero}."
            ) from None

        return quarto

    def buscar(self, numero: int) -> Quarto:
        """Consulta um quarto pelo número."""
        chave = self._converter_chave(numero)
        try:
            registro = self._repositorio.buscar(chave)
        except NaoEncontradoError:
            raise NaoEncontradoError(f"Quarto {numero} não encontrado.") from None

        return self._deserializar(registro)

    def listar(self, tipo: str | None = None) -> list[Quarto]:
        """Lista todos os quartos cadastrados, com filtro opcional por categoria."""
        tipo_normalizado: str | None = None
        if tipo is not None:
            self._obter_classe_categoria(tipo)
            tipo_normalizado = tipo.strip().lower()

        registros = self._repositorio.listar()
        quartos = [self._deserializar(registro) for registro in registros.values()]

        if tipo_normalizado is not None:
            quartos = [quarto for quarto in quartos if quarto.tipo == tipo_normalizado]

        quartos.sort(key=lambda quarto: quarto.numero)
        return quartos

    def atualizar_disponibilidade(self, numero: int, disponivel: bool) -> Quarto:
        """Atualiza a disponibilidade de um quarto existente."""
        quarto = self.buscar(numero)
        quarto.disponivel = disponivel
        self._repositorio.atualizar(str(quarto.numero), self._serializar(quarto))
        return quarto

    def excluir(self, numero: int) -> None:
        """Remove um quarto cadastrado pelo número."""
        chave = self._converter_chave(numero)
        with bloqueio_reservas:
            if tem_reserva_vinculada(self._repositorio_reservas, "quarto_numero", numero):
                raise ConflitoError(f"O quarto {numero} possui reservas vinculadas.")

            try:
                self._repositorio.excluir(chave)
            except NaoEncontradoError:
                raise NaoEncontradoError(f"Quarto {numero} não encontrado.") from None

    @staticmethod
    def _converter_chave(numero: int) -> str:
        if isinstance(numero, bool) or not isinstance(numero, int) or numero <= 0:
            raise DadoInvalidoError("O número do quarto deve ser um inteiro positivo.")
        return str(numero)

    @staticmethod
    def _obter_classe_categoria(tipo: object) -> type[Quarto]:
        if not isinstance(tipo, str) or not tipo.strip():
            raise DadoInvalidoError(
                "A categoria do quarto deve ser informada (standard, luxo ou suite)."
            )

        chave = tipo.strip().lower()
        classe_quarto = CATEGORIAS_QUARTO.get(chave)
        if classe_quarto is None:
            raise DadoInvalidoError(
                f"Categoria de quarto inválida: '{tipo}'. Use standard, luxo ou suite."
            )
        return classe_quarto

    @staticmethod
    def _serializar(quarto: Quarto) -> Registro:
        return {
            "numero": quarto.numero,
            "tipo": quarto.tipo,
            "disponivel": quarto.disponivel,
        }

    def _deserializar(self, registro: Registro) -> Quarto:
        classe_quarto = self._obter_classe_categoria(registro.get("tipo"))
        numero = registro.get("numero")
        disponivel = registro.get("disponivel", True)
        if not isinstance(numero, int) or isinstance(numero, bool):
            raise DadoInvalidoError("Registro de quarto inválido: número ausente ou inválido.")
        if not isinstance(disponivel, bool):
            raise DadoInvalidoError("Registro de quarto inválido: disponibilidade inválida.")
        return classe_quarto(numero=numero, disponivel=disponivel)
