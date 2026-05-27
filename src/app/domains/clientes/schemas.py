from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClienteCreate(BaseModel):
    cliente_nome: str = Field(min_length=1, max_length=200)
    cliente_email: EmailStr
    tipo_solicitacao: str = Field(min_length=1, max_length=100)
    valor_patrimonio: Decimal = Field(ge=0, max_digits=18, decimal_places=2)


class ClienteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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
