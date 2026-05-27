from fastapi import APIRouter, status

from app.api.deps import SessionDep
from app.domains.clientes.service import ClienteService
from app.domains.webhooks.schemas import PipefyCardUpdatedEvent, WebhookAck

router = APIRouter(prefix="/webhooks/pipefy", tags=["webhooks"])


@router.post(
    "/card-updated",
    response_model=WebhookAck,
    status_code=status.HTTP_200_OK,
)
async def card_updated(event: PipefyCardUpdatedEvent, session: SessionDep) -> WebhookAck:
    service = ClienteService(session)
    cliente = await service.processar_webhook(
        event_id=event.event_id,
        card_id=event.card_id,
        cliente_email=event.cliente_email,
    )
    return WebhookAck(
        event_id=event.event_id,
        cliente_email=cliente.email,
        status=cliente.status,
        prioridade=cliente.prioridade or "",
    )
