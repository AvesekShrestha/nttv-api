from typing import Optional

from pydantic import BaseModel

from ticket.application.ticket.dto.ticket_create_dto import TicketLocationDTO



class TicketCreatedEvent(BaseModel):
    ticket_id: str
    category_id: str
    priority: str
    created_by: str
    location: Optional[TicketLocationDTO] = None
