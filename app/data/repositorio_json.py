import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from app.data.repositorio import Registro, Repositorio
from app.models.excecoes import ConflitoError, NaoEncontradoError


_bloqueio_arquivo = Lock()


class RepositorioJson(Repositorio):
    """Armazena uma coleção de registros em um arquivo JSON."""

    def __init__(self, caminho: str | Path) -> None:
        self._caminho = Path(caminho)

    def listar(self) -> dict[str, Registro]:
        with _bloqueio_arquivo:
            return self._ler()

    def buscar(self, identificador: str) -> Registro:
        return self._buscar_registro(self.listar(), identificador)

    def adicionar(self, identificador: str, registro: Registro) -> None:
        with _bloqueio_arquivo:
            registros = self._ler()
            if identificador in registros:
                raise ConflitoError(f"O registro '{identificador}' já existe.")

            registros[identificador] = registro
            self._gravar(registros)

    def atualizar(self, identificador: str, registro: Registro) -> None:
        with _bloqueio_arquivo:
            registros = self._ler()
            self._buscar_registro(registros, identificador)
            registros[identificador] = registro
            self._gravar(registros)

    def excluir(self, identificador: str) -> None:
        with _bloqueio_arquivo:
            registros = self._ler()
            self._buscar_registro(registros, identificador)
            del registros[identificador]
            self._gravar(registros)

    @staticmethod
    def _buscar_registro(
        registros: dict[str, Registro], identificador: str
    ) -> Registro:
        try:
            return registros[identificador]
        except KeyError:
            raise NaoEncontradoError(
                f"O registro '{identificador}' não foi encontrado."
            ) from None

    def _ler(self) -> dict[str, Registro]:
        try:
            with self._caminho.open(encoding="utf-8") as arquivo:
                registros = json.load(arquivo)
        except FileNotFoundError:
            return {}

        if not isinstance(registros, dict) or any(
            not isinstance(registro, dict) for registro in registros.values()
        ):
            raise ValueError(f"Formato inválido no arquivo '{self._caminho}'.")

        return registros

    def _gravar(self, registros: dict[str, Registro]) -> None:
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        temporario = NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=self._caminho.parent,
            prefix=f".{self._caminho.name}.",
            suffix=".tmp",
            delete=False,
        )
        caminho_temporario = Path(temporario.name)
        try:
            with temporario:
                json.dump(registros, temporario, ensure_ascii=False, indent=2, allow_nan=False)
                temporario.write("\n")

            caminho_temporario.replace(self._caminho)
        finally:
            caminho_temporario.unlink(missing_ok=True)
