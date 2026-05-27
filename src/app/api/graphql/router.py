from strawberry.fastapi import GraphQLRouter

from app.api.deps import SessionDep
from app.api.graphql.context import GraphQLContext
from app.api.graphql.schema import schema


async def get_context(session: SessionDep) -> GraphQLContext:
    return GraphQLContext(session=session)


graphql_router: GraphQLRouter[GraphQLContext, None] = GraphQLRouter(
    schema,
    context_getter=get_context,
)
