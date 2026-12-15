from pydantic import BaseModel, EmailStr, Field

from authentication.domain.shared.level import Level
from authentication.domain.users.user_role import UserRole


class UserUpdateDTO(BaseModel):
    username: str | None = None
