from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.clientes.models import Cliente, ProcessedEvent


class ClienteRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> Cliente | None:
        result = await self.session.execute(select(Cliente).where(Cliente.email == email))
        return result.scalar_one_or_none()

    async def add(self, cliente: Cliente) -> Cliente:
        self.session.add(cliente)
        await self.session.flush()
        await self.session.refresh(cliente)
        return cliente


class ProcessedEventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def exists(self, event_id: str) -> bool:
        result = await self.session.execute(
            select(ProcessedEvent.event_id).where(ProcessedEvent.event_id == event_id)
        )
        return result.scalar_one_or_none() is not None

    async def record(self, event_id: str, card_id: str) -> None:
        self.session.add(ProcessedEvent(event_id=event_id, card_id=card_id))
        await self.session.flush()
