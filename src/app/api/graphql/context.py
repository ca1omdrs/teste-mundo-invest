from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import BaseContext


class GraphQLContext(BaseContext):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__()
        self.session = session
