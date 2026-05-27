from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.domains.clientes.models import (
    PRIORIDADE_ALTA,
    PRIORIDADE_NORMAL,
    STATUS_AGUARDANDO,
    STATUS_PROCESSADO,
    Cliente,
)
from app.domains.clientes.repository import ClienteRepository, ProcessedEventRepository
from app.domains.clientes.schemas import ClienteCreate
from app.integrations.pipefy.client import PipefyClient

LIMITE_PATRIMONIO_ALTO = Decimal("200000")


class ClienteJaExiste(AppError):
    status_code = 409
    code = "cliente_ja_existe"


class ClienteNaoEncontrado(AppError):
    status_code = 404
    code = "cliente_nao_encontrado"


def calcular_prioridade(valor_patrimonio: Decimal) -> str:
    return (
        PRIORIDADE_ALTA if valor_patrimonio >= LIMITE_PATRIMONIO_ALTO else PRIORIDADE_NORMAL
    )


class ClienteService:
    def __init__(
        self,
        session: AsyncSession,
        pipefy: PipefyClient | None = None,
    ) -> None:
        self.session = session
        self.clientes = ClienteRepository(session)
        self.events = ProcessedEventRepository(session)
        self.pipefy = pipefy or PipefyClient()

    async def criar_cliente(self, payload: ClienteCreate) -> Cliente:
        cliente = Cliente(
            nome=payload.cliente_nome,
            email=payload.cliente_email,
            tipo_solicitacao=payload.tipo_solicitacao,
            valor_patrimonio=payload.valor_patrimonio,
            status=STATUS_AGUARDANDO,
        )
        try:
            cliente = await self.clientes.add(cliente)
        except IntegrityError as exc:
            await self.session.rollback()
            raise ClienteJaExiste(
                f"Cliente com e-mail '{payload.cliente_email}' já cadastrado."
            ) from exc

        # Boilerplate Pipefy: monta e "envia" a mutation createCard.
        pipefy_resp = await self.pipefy.create_card(
            cliente_nome=cliente.nome,
            cliente_email=cliente.email,
            valor_patrimonio=cliente.valor_patrimonio,
        )
        card_id = pipefy_resp.get("data", {}).get("createCard", {}).get("card", {}).get("id")
        if card_id:
            cliente.pipefy_card_id = card_id
            await self.session.flush()

        await self.session.commit()
        await self.session.refresh(cliente)
        return cliente

    async def processar_webhook(
        self,
        *,
        event_id: str,
        card_id: str,
        cliente_email: str,
    ) -> Cliente:
        if await self.events.exists(event_id):
            raise AppError(
                f"Evento '{event_id}' já processado.",
                code="evento_duplicado",
                status_code=409,
            )

        cliente = await self.clientes.get_by_email(cliente_email)
        if cliente is None:
            raise ClienteNaoEncontrado(
                f"Cliente com e-mail '{cliente_email}' não encontrado."
            )

        prioridade = calcular_prioridade(cliente.valor_patrimonio)

        cliente.status = STATUS_PROCESSADO
        cliente.prioridade = prioridade
        if cliente.pipefy_card_id is None:
            cliente.pipefy_card_id = card_id

        await self.events.record(event_id=event_id, card_id=card_id)
        await self.session.commit()
        await self.session.refresh(cliente)
        return cliente
