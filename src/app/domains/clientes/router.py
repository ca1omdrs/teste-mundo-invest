from fastapi import APIRouter, status

from app.api.deps import SessionDep
from app.domains.clientes.schemas import ClienteCreate, ClienteOut
from app.domains.clientes.service import ClienteService

router = APIRouter(tags=["clientes"])


@router.post(
    "/clientes",
    response_model=ClienteOut,
    status_code=status.HTTP_201_CREATED,
)
async def criar_cliente(payload: ClienteCreate, session: SessionDep) -> ClienteOut:
    service = ClienteService(session)
    cliente = await service.criar_cliente(payload)
    return ClienteOut.model_validate(cliente)
