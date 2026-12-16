from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TicketCommentResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    ticket_id: str
    assignment_id: str
    created_by: str
    content: str
    created_at: datetime | None
