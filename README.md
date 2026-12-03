# API de Gerenciamento de Pousada

Projeto da disciplina de Programação Orientada a Objetos da FATEC Mogi das Cruzes. A API REST usa Python, FastAPI e Pydantic para gerenciar quartos, cadastrar hóspedes e registrar reservas.

## Como executar

Na raiz do projeto, crie e ative um ambiente virtual. No PowerShell, execute os comandos abaixo.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app
```

Abra a [documentação interativa](http://127.0.0.1:8000/docs) para consultar os schemas e fazer requisições. O [esquema OpenAPI](http://127.0.0.1:8000/openapi.json) também está disponível.

## Rotas

| Método | Rota | Operação | Sucesso |
| --- | --- | --- | --- |
| GET | `/quartos` | Lista quartos. Aceita o filtro `?tipo=standard`, `luxo` ou `suite`. | 200 |
| POST | `/quartos` | Cadastra um quarto. | 201 |
| GET | `/quartos/{numero}` | Consulta um quarto pelo número. | 200 |
| PATCH | `/quartos/{numero}` | Atualiza a disponibilidade do quarto. | 200 |
| DELETE | `/quartos/{numero}` | Exclui um quarto sem reservas vinculadas. | 204 |
| POST | `/hospedes` | Cadastra um hóspede. | 201 |
| GET | `/hospedes/{hospede_id}` | Consulta um hóspede pelo identificador. | 200 |
| POST | `/reservas` | Cria uma reserva e retorna o valor calculado. | 201 |
| GET | `/reservas/{reserva_id}` | Consulta uma reserva pelo identificador. | 200 |
| GET | `/reservas/{reserva_id}/calculo` | Consulta o número de diárias e o valor total. | 200 |

A API retorna `404` quando o recurso solicitado não existe, `409` quando a operação entra em conflito com o estado atual e `422` quando os dados são inválidos.

## Exemplo de reserva

Cadastre um quarto com `POST /quartos` e o corpo `{"numero": 7, "tipo": "suite"}`. Cadastre um hóspede com `POST /hospedes` e o corpo `{"nome": "Ana"}`. Use o identificador retornado no campo `hospede_id` de `POST /reservas`.

```json
{
  "quarto_numero": 7,
  "hospede_id": 1,
  "data_entrada": "2026-12-04",
  "data_saida": "2026-12-06",
  "quantidade_hospedes": 2
}
```

Nesse exemplo, a resposta contém duas diárias e `"valor_total": "880.00"`. Os valores monetários são representados como texto nas respostas JSON.

## Regras de negócio

| Categoria | Diária | Capacidade máxima | Taxa de serviço |
| --- | ---: | ---: | ---: |
| Standard | R$ 150,00 | 2 | — |
| Luxo | R$ 250,00 | 3 | — |
| Suite | R$ 400,00 | 4 | 10% sobre a hospedagem |

- A saída deve ser posterior à entrada. A diferença entre as datas determina o número de diárias.
- A quantidade de hóspedes deve ser positiva e respeitar a capacidade do quarto.
- Reservas do mesmo quarto não podem se sobrepor. Uma nova reserva pode começar na data de saída da anterior.
- Um quarto indisponível não aceita novas reservas. Quartos com reservas vinculadas não podem ser excluídos.

## Organização e persistência

- `app/models/` contém as entidades e as regras de negócio. `Quarto` é abstrata e `Reserva` combina um quarto e um hóspede, delegando o cálculo da hospedagem ao quarto.
- `app/controllers/` coordena as operações do domínio e o acesso aos repositórios.
- `app/routes/` contém as rotas HTTP e os schemas Pydantic. `main.py` monta a aplicação e traduz as exceções de domínio.
- `app/data/` contém o contrato `Repositorio` e a implementação `RepositorioJson`.
- `tests/` contém os testes unitários e de integração.

A aplicação grava os arquivos `quartos.json`, `hospedes.json` e `reservas.json` na pasta local `dados/`. Os registros permanecem disponíveis após reiniciar a API. Execute a aplicação com um único processo do Uvicorn para que as operações sobre os arquivos compartilhem os mesmos bloqueios.

## Testes

Com o ambiente virtual ativo, execute:

```powershell
pytest
```

Os testes de integração sobem a API localmente e usam um diretório temporário de dados.
