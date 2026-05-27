from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.database import session_scope


def _get_sessionmaker(request: Request) -> async_sessionmaker[AsyncSession]:
    return request.app.state.sessionmaker  # type: ignore[no-any-return]


async def get_db_session(
    sessionmaker: Annotated[async_sessionmaker[AsyncSession], Depends(_get_sessionmaker)],
) -> AsyncIterator[AsyncSession]:
    async for session in session_scope(sessionmaker):
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
