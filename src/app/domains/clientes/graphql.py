from datetime import datetime
from decimal import Decimal

import strawberry
from strawberry.types import Info

from app.api.graphql.context import GraphQLContext
from app.domains.clientes.models import Cliente
from app.domains.clientes.repository import ClienteRepository
from app.domains.clientes.schemas import ClienteCreate
from app.domains.clientes.service import ClienteService


@strawberry.type(name="Cliente")
class ClienteType:
    id: int
    nome: str
    email: str
    tipo_solicitacao: str
    valor_patrimonio: Decimal
    status: str
    prioridade: str | None
    pipefy_card_id: str | None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, cliente: Cliente) -> "ClienteType":
        return cls(
            id=cliente.id,
            nome=cliente.nome,
            email=cliente.email,
            tipo_solicitacao=cliente.tipo_solicitacao,
            valor_patrimonio=cliente.valor_patrimonio,
            status=cliente.status,
            prioridade=cliente.prioridade,
            pipefy_card_id=cliente.pipefy_card_id,
            created_at=cliente.created_at,
            updated_at=cliente.updated_at,
        )


@strawberry.input
class ClienteCreateInput:
    cliente_nome: str
    cliente_email: str
    tipo_solicitacao: str
    valor_patrimonio: Decimal


@strawberry.type
class ClienteQuery:
    @strawberry.field
    async def cliente_por_email(
        self,
        info: Info[GraphQLContext, None],
        email: str,
    ) -> ClienteType | None:
        repo = ClienteRepository(info.context.session)
        cliente = await repo.get_by_email(email)
        return ClienteType.from_model(cliente) if cliente else None


@strawberry.type
class ClienteMutation:
    @strawberry.mutation
    async def criar_cliente(
        self,
        info: Info[GraphQLContext, None],
        dados: ClienteCreateInput,
    ) -> ClienteType:
        service = ClienteService(info.context.session)
        payload = ClienteCreate(
            cliente_nome=dados.cliente_nome,
            cliente_email=dados.cliente_email,
            tipo_solicitacao=dados.tipo_solicitacao,
            valor_patrimonio=dados.valor_patrimonio,
        )
        cliente = await service.criar_cliente(payload)
        return ClienteType.from_model(cliente)
