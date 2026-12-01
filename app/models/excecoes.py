class ErroNegocio(Exception):
    """Classe base para as exceções de regras de negócio."""

    def __init__(self, mensagem: str = "Erro de regra de negócio.") -> None:
        self.mensagem = mensagem
        super().__init__(mensagem)


class NaoEncontradoError(ErroNegocio):
    """Exceção lançada quando um recurso solicitado não é encontrado."""


class ConflitoError(ErroNegocio):
    """Exceção lançada quando ocorre um conflito com as regras de negócio."""


class DadoInvalidoError(ErroNegocio):
    """Exceção lançada quando um dado viola uma regra de negócio."""
