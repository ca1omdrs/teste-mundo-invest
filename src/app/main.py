from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.graphql.router import graphql_router
from app.api.v1.router import api_router as api_v1_router
from app.core.config import Settings, get_settings
from app.core.database import build_engine, build_sessionmaker
from app.core.exceptions import install_exception_handlers
from app.core.logging import configure_logging
from app.domains.clientes.router import router as clientes_router
from app.domains.webhooks.router import router as webhooks_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = get_settings()
    configure_logging(settings.app_log_level)

    engine = build_engine(settings)
    sessionmaker = build_sessionmaker(engine)

    app.state.settings = settings
    app.state.engine = engine
    app.state.sessionmaker = sessionmaker

    try:
        yield
    finally:
        await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="teste-mundo-invest",
        version="0.1.0",
        debug=settings.app_debug,
        lifespan=lifespan,
    )
    install_exception_handlers(app)
    app.include_router(api_v1_router, prefix="/api/v1")
    app.include_router(graphql_router, prefix="/graphql")
    # Endpoints do teste técnico ficam na raiz, conforme a spec.
    app.include_router(clientes_router)
    app.include_router(webhooks_router)
    return app


app = create_app()
