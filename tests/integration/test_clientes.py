from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import build_engine, build_sessionmaker
from app.domains.clientes.models import (
    PRIORIDADE_ALTA,
    PRIORIDADE_NORMAL,
    STATUS_AGUARDANDO,
    STATUS_PROCESSADO,
    Cliente,
    ProcessedEvent,
)


async def _fetch_cliente(email: str) -> Cliente | None:
    engine = build_engine(get_settings())
    sessionmaker = build_sessionmaker(engine)
    async with sessionmaker() as session:
        result = await session.execute(select(Cliente).where(Cliente.email == email))
        cliente = result.scalar_one_or_none()
    await engine.dispose()
    return cliente


async def _count_processed_events(event_id: str) -> int:
    engine = build_engine(get_settings())
    sessionmaker = build_sessionmaker(engine)
    async with sessionmaker() as session:
        result = await session.execute(
            select(ProcessedEvent).where(ProcessedEvent.event_id == event_id)
        )
        rows = result.scalars().all()
    await engine.dispose()
    return len(rows)


async def test_criar_cliente_persiste_com_status_aguardando(client: AsyncClient) -> None:
    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000,
    }

    response = await client.post("/clientes", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "joao.silva@example.com"
    assert body["status"] == STATUS_AGUARDANDO
    assert body["prioridade"] is None
    assert body["pipefy_card_id"] == "stub-card-id"

    cliente = await _fetch_cliente("joao.silva@example.com")
    assert cliente is not None
    assert cliente.nome == "João Silva"
    assert cliente.status == STATUS_AGUARDANDO
    assert cliente.valor_patrimonio == Decimal("250000.00")


@pytest.mark.parametrize(
    ("valor_patrimonio", "prioridade_esperada"),
    [
        (250000, PRIORIDADE_ALTA),
        (200000, PRIORIDADE_ALTA),
        (199999, PRIORIDADE_NORMAL),
        (50000, PRIORIDADE_NORMAL),
    ],
)
async def test_webhook_aplica_prioridade_pelo_patrimonio(
    client: AsyncClient,
    valor_patrimonio: int,
    prioridade_esperada: str,
) -> None:
    email = f"cliente-{valor_patrimonio}@example.com"
    create_resp = await client.post(
        "/clientes",
        json={
            "cliente_nome": "Maria Souza",
            "cliente_email": email,
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": valor_patrimonio,
        },
    )
    assert create_resp.status_code == 201

    webhook_resp = await client.post(
        "/webhooks/pipefy/card-updated",
        json={
            "event_id": f"evt-{valor_patrimonio}",
            "card_id": "card_456",
            "cliente_email": email,
            "timestamp": "2026-05-18T12:00:00Z",
        },
    )

    assert webhook_resp.status_code == 200
    body = webhook_resp.json()
    assert body["status"] == STATUS_PROCESSADO
    assert body["prioridade"] == prioridade_esperada

    cliente = await _fetch_cliente(email)
    assert cliente is not None
    assert cliente.status == STATUS_PROCESSADO
    assert cliente.prioridade == prioridade_esperada


async def test_webhook_bloqueia_event_id_duplicado(client: AsyncClient) -> None:
    email = "duplicado@example.com"
    await client.post(
        "/clientes",
        json={
            "cliente_nome": "Carlos Lima",
            "cliente_email": email,
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 300000,
        },
    )

    payload = {
        "event_id": "evt_123",
        "card_id": "card_456",
        "cliente_email": email,
        "timestamp": "2026-05-18T12:00:00Z",
    }

    first = await client.post("/webhooks/pipefy/card-updated", json=payload)
    second = await client.post("/webhooks/pipefy/card-updated", json=payload)

    assert first.status_code == 200
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "evento_duplicado"
    assert await _count_processed_events("evt_123") == 1
