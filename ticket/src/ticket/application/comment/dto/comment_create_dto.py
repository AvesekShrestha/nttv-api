from pydantic import BaseModel, ConfigDict, Field


class TicketCommentCreateDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(
        min_length=1,
        max_length=5000,
    )
