from typing import Optional

from pydantic import BaseModel


class TicketLocationDTO(BaseModel):
    latitude: float
    longitude: float


class TicketCreatedEvent(BaseModel):
    ticket_id: str
    category_id: str
    priority: str
    created_by: str
    location: Optional[TicketLocationDTO] = None
