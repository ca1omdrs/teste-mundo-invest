# teste-mundo-invest

Serviço FastAPI assíncrono com PostgreSQL e GraphQL (Strawberry) para o teste técnico de Backend do Mundo Invest. Cobre criação de clientes com envio da mutation `createCard` para o Pipefy e webhook idempotente que recebe as atualizações de card vindas do Pipefy. A chamada HTTP real ao Pipefy está stubada em `src/app/integrations/pipefy/client.py` (`_simulate`); o restante da pipeline está completo.

## Stack

Python 3.13 gerenciado por uv. FastAPI com Uvicorn para REST, Strawberry para GraphQL em `/graphql`, SQLAlchemy 2.0 async com asyncpg, Alembic em modo async, Pydantic v2 e pydantic-settings, pytest-asyncio com httpx, ruff e mypy strict, Docker multi-stage com docker-compose.

## Como rodar

Modo padrão (Docker sobe Postgres, aplica migrations e inicia o app em `http://localhost:8000`):

```bash
docker compose up --build
```

Modo dev com hot-reload:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Localmente, sem o container do app (Postgres ainda precisa estar acessível; dica: `docker compose up postgres` para subir só o banco):

```bash
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run fastapi dev src/app/main.py
```

Acessos úteis:

- Swagger em `/docs`
- GraphQL Playground em `/graphql`
- Health em `/api/v1/health`
- Collection Postman em `postman/` (importar `*.postman_collection.json` + `*.postman_environment.json`)

## Testes, lint e tipos

```bash
uv run pytest
uv run ruff check .
uv run ruff format .
uv run mypy
```

Os testes truncam `clientes` e `processed_events` entre cada caso, então precisam de Postgres acessível pela `DATABASE_URL`.

## Migrations

```bash
uv run alembic revision --autogenerate -m "mensagem"
uv run alembic upgrade head
uv run alembic downgrade -1
```

Modelos novos precisam ser importados em `src/app/db_metadata.py` para o autogenerate enxergar.

## Endpoints

`POST /clientes` cria cliente em status "Aguardando Análise" e monta a mutation `createCard`. Erros: 409 `cliente_ja_existe`, 422 para payload inválido.

`POST /webhooks/pipefy/card-updated` recebe a notificação de atualização vinda do Pipefy. É idempotente por `event_id` e atualiza o cliente local para "Processado" com a prioridade calculada. Regra de prioridade: `valor_patrimonio >= 200000` vira `prioridade_alta`, senão `prioridade_normal`. Erros: 409 `evento_duplicado` e 404 `cliente_nao_encontrado` (o `event_id` não é gravado em 404, permitindo retry depois que o cliente existir).

`POST /graphql` expõe `health`, `clientePorEmail` e a mutation `criarCliente`, compartilhando o mesmo `ClienteService` do lado REST.

## Migração para AWS

- A API REST e o GraphQL passam a rodar em Lambda, atrás do API Gateway.
- O webhook ganha uma fila no meio do caminho: a API confirma o recebimento imediatamente e um worker processa o evento depois. Isso evita perder webhook se o banco ou o Pipefy estiverem lentos e dá novas tentativas automáticas em caso de falha.
- O banco de clientes vira PostgreSQL gerenciado (Aurora), preservando o SQL e as migrations atuais.
- O controle de eventos duplicados sai do Postgres e vai para uma tabela chave-valor (DynamoDB) com expiração automática, mais barata e mais rápida para esse uso.
- Segredos (token do Pipefy, conexão do banco) ficam no cofre gerenciado da AWS, não em variáveis de ambiente.
- Logs, métricas e rastreamento ficam centralizados no CloudWatch.
- Deploy automatizado com infraestrutura como código e pipeline no GitHub Actions.

Fluxo do webhook em produção:

```
Pipefy -> API Gateway -> Lambda -> Fila -> Worker -> Banco e Pipefy
```
