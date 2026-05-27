from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class PipefyCardUpdatedEvent(BaseModel):
    event_id: str = Field(min_length=1, max_length=128)
    card_id: str = Field(min_length=1, max_length=64)
    cliente_email: EmailStr
    timestamp: datetime


class WebhookAck(BaseModel):
    event_id: str
    cliente_email: str
    status: str
    prioridade: str
