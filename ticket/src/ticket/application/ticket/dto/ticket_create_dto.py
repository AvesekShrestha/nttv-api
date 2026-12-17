from pydantic import BaseModel, Field, ConfigDict

from ticket.domain.ticket.ticket_priority import TicketPriority


class TicketLocationDTO(BaseModel):
    latitude: float = Field(
        ge=-90,
        le=90,
    )

    longitude: float = Field(
        ge=-180,
        le=180,
    )


class TicketCreateDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        min_length=1,
        max_length=255,
    )

    description: str = Field(
        min_length=1,
    )

    priority: str = Field(
        default=TicketPriority.MEDIUM.value,
    )

    category_id: str = Field(
        min_length=1,
        max_length=30,
    )

    location: TicketLocationDTO | None = None
