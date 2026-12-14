from pydantic import BaseModel, EmailStr, Field

from authentication.domain.shared.level import Level
from authentication.domain.users.user_role import UserRole


class CreateStaffDTO(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(min_length=8)
    role: UserRole
    level: Level | None = None
