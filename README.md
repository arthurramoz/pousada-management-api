# API de Gerenciamento de Pousada

Projeto acadêmico da disciplina de Programação Orientada a Objetos da FATEC Mogi das Cruzes. A API REST será usada para gerenciar quartos, hóspedes e reservas.

## Como executar

Na raiz do projeto, crie um ambiente virtual com `python -m venv .venv`. No PowerShell, ative-o com `.\.venv\Scripts\Activate.ps1`. Em seguida, instale as dependências e inicie o servidor.

```sh
pip install -r requirements.txt
uvicorn main:app
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Organização

- `app/models/` reúne os modelos de domínio e as regras de negócio.
- `app/controllers/` coordena as operações entre os modelos e os repositórios.
- `app/routes/` reúne as rotas HTTP e os schemas de entrada e saída.
- `app/data/` reúne os repositórios e a persistência em JSON.
- `tests/` fica reservado para os testes automatizados.

A estrutura inicial disponibiliza a documentação do FastAPI. As rotas de negócio serão implementadas nas próximas etapas.
