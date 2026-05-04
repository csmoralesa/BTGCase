# Digital Library API

API REST em Python para gerenciamento de uma biblioteca digital, desenvolvida
com FastAPI, Pydantic e uma arquitetura em camadas.

## Funcionalidades

- Cadastro, listagem, busca, atualização e exclusão de usuários
- Autenticação com bearer token JWT
- Cadastro e listagem paginada de livros
- Validação de ISBN único
- Consulta de disponibilidade de livros
- Realização de empréstimos com prazo padrão de 14 dias
- Devolução de empréstimos com multa de R$ 2,00 por dia de atraso
- Listagem de empréstimos ativos, atrasados e histórico por usuário
- Limite de 3 empréstimos ativos por usuário
- Documentação automática com Swagger/OpenAPI
- Reservas de livros
- Cache em memória para consultas frequentes de livros
- Rate limiting por IP com resposta `429 Too Many Requests`
- Logging estruturado das requisições
- Notificações de vencimento próximo
- Renovação de empréstimos
- Exportação de relatórios em CSV e PDF
- Métricas em `/metrics`
- Frontend simples em `/app`
- Health check em `/health`
- Testes automatizados de API

## Decisões arquiteturais

O projeto segue uma separação inspirada em Clean Architecture:

- `app/domain`: entidades e contratos de repositório
- `app/application`: casos de uso, regras de negócio, autenticação e exceções
- `app/infrastructure`: implementações concretas de persistência em memória
- `app/presentation`: rotas FastAPI, schemas Pydantic e dependências

A persistência em memória foi escolhida para manter o case simples de executar e
avaliar. Os contratos em `app/domain/repositories.py` permitem substituir essa
camada por SQLAlchemy, MongoDB ou outro banco sem alterar as regras de negócio.

## Requisitos

- Python 3.10+
- `pip`

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Execução

```bash
uvicorn app.main:app --reload --port 8001
```

URLs úteis:

- Swagger UI: http://127.0.0.1:8001/docs
- ReDoc: http://127.0.0.1:8001/redoc
- OpenAPI JSON: http://127.0.0.1:8001/openapi.json
- Health check: http://127.0.0.1:8001/health

## Autenticação

Crie um usuário:

```bash
curl -X POST http://127.0.0.1:8001/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ada Lovelace",
    "email": "ada@example.com",
    "password": "strong-password",
    "active": true
  }'
```

Gere um token:

```bash
curl -X POST http://127.0.0.1:8001/auth/token \
  -H "Content-Type: application/json" \
  -d '{
    "email": "ada@example.com",
    "password": "strong-password"
  }'
```

Use o valor de `access_token` no header:

```text
Authorization: Bearer <access_token>
```

## Endpoints principais

- `GET /health`
- `POST /auth/token`
- `GET /users?page=1&size=20`
- `POST /users`
- `GET /users/{user_id}`
- `PUT /users/{user_id}`
- `DELETE /users/{user_id}`
- `GET /users/{user_id}/loans`
- `GET /books?page=1&size=20`
- `POST /books`
- `GET /books/{book_id}`
- `GET /books/{book_id}/availability`
- `GET /loans?status=active&overdue=false&page=1&size=20`
- `POST /loans`
- `POST /loans/{loan_id}/return`
- `POST /loans/{loan_id}/renew`
- `GET /reservations?page=1&size=20`
- `POST /reservations`
- `POST /reservations/{reservation_id}/cancel`
- `GET /notifications/due-soon?days=3`
- `GET /reports/loans.csv`
- `GET /reports/loans.pdf`
- `GET /metrics`
- `GET /app`

## Exemplos

Também existe um exemplo executável em Python:

```bash
python examples/api_usage.py
```

Esse script cria um usuário, autentica, cadastra livro, cria empréstimo, renova,
devolve com cálculo de multa, cria reserva, consulta notificações, exporta CSV e
consulta métricas.

Cadastrar livro:

```bash
curl -X POST http://127.0.0.1:8001/books \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "isbn": "9780132350884",
    "published_year": 2008,
    "total_copies": 2
  }'
```

Realizar empréstimo:

```bash
curl -X POST http://127.0.0.1:8001/loans \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "<user_id>",
    "book_id": "<book_id>",
    "borrowed_at": "2026-05-01"
  }'
```

Processar devolução:

```bash
curl -X POST http://127.0.0.1:8001/loans/<loan_id>/return \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "returned_at": "2026-05-18"
  }'
```

Com empréstimo em `2026-05-01`, o vencimento será `2026-05-15`. A devolução em
`2026-05-18` gera 3 dias de atraso e multa de R$ 6,00.

Renovar empréstimo:

```bash
curl -X POST http://127.0.0.1:8001/loans/<loan_id>/renew \
  -H "Authorization: Bearer <access_token>"
```

Criar reserva:

```bash
curl -X POST http://127.0.0.1:8001/reservations \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "<user_id>",
    "book_id": "<book_id>"
  }'
```

Consultar notificações de vencimento:

```bash
curl http://127.0.0.1:8001/notifications/due-soon?days=7 \
  -H "Authorization: Bearer <access_token>"
```

Exportar relatórios:

```bash
curl http://127.0.0.1:8001/reports/loans.csv \
  -H "Authorization: Bearer <access_token>"

curl http://127.0.0.1:8001/reports/loans.pdf \
  -H "Authorization: Bearer <access_token>" \
  -o loans.pdf
```

## Testes

```bash
pytest
```

Os testes cobrem autenticação, usuários, livros, disponibilidade, empréstimos,
devolução com multa, cache, reservas, renovação, notificações, relatórios,
métricas, frontend e documentação OpenAPI.
