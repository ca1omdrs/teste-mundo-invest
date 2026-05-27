from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import build_engine
from app.main import create_app


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app()
    transport = ASGITransport(app=app)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=transport, base_url="http://testserver") as ac,
    ):
        yield ac


@pytest.fixture(autouse=True)
async def _clean_db() -> AsyncIterator[None]:
    """Trunca tabelas mutáveis antes de cada teste."""
    engine = build_engine(get_settings())
    try:
        async with engine.begin() as conn:
            await conn.execute(
                text("TRUNCATE TABLE clientes, processed_events RESTART IDENTITY CASCADE")
            )
        yield
    finally:
        await engine.dispose()
