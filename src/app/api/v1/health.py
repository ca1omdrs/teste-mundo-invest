from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text

from app.api.deps import SessionDep

router = APIRouter(tags=["health"])


class HealthStatus(BaseModel):
    status: str
    database: str


@router.get("/health", response_model=HealthStatus)
async def health(session: SessionDep) -> HealthStatus:
    """Liveness + database connectivity check."""
    result = await session.execute(text("SELECT 1"))
    db_ok = result.scalar_one() == 1
    return HealthStatus(
        status="ok",
        database="ok" if db_ok else "degraded",
    )
