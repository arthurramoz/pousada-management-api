from app.models.excecoes import DadoInvalidoError


class Hospede:
    """Representa um hóspede da pousada."""

    def __init__(
        self,
        nome: str,
        email: str | None = None,
        telefone: str | None = None,
    ) -> None:
        self.nome = nome
        self.email = email
        self.telefone = telefone

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalidoError("O nome do hóspede não pode estar vazio.")
        self._nome = valor.strip()

    @property
    def email(self) -> str | None:
        return self._email

    @email.setter
    def email(self, valor: str | None) -> None:
        if valor is None:
            self._email = None
            return
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalidoError("O e-mail do hóspede não pode estar vazio.")
        self._email = valor.strip()

    @property
    def telefone(self) -> str | None:
        return self._telefone

    @telefone.setter
    def telefone(self, valor: str | None) -> None:
        if valor is None:
            self._telefone = None
            return
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalidoError("O telefone do hóspede não pode estar vazio.")
        self._telefone = valor.strip()
