from datetime import datetime
from pydantic import BaseModel, ConfigDict


class UserResponseDTO(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: str
    username: str
    email: str
    role: str
    level: str | None
    is_active: bool
    is_available: bool
    created_at: datetime | None
    updated_at: datetime | None
