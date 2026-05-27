import strawberry

from app.domains.clientes.graphql import ClienteMutation, ClienteQuery


@strawberry.type
class Query(ClienteQuery):
    @strawberry.field
    def health(self) -> str:
        return "ok"


@strawberry.type
class Mutation(ClienteMutation):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
