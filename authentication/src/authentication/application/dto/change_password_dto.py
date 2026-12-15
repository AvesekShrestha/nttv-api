from pydantic import BaseModel, EmailStr, Field


class ChangePasswordDTO(BaseModel):
    email: EmailStr
    current_password : str = Field(
        min_length=8,
        max_length=128
    )
    new_password: str = Field(
        min_length=8,
        max_length=128,
    )

    confirm_password : str = Field(
        min_length=8,
        max_length=128,
    )
