from pydantic import BaseModel, EmailStr, Field


class ChangeAvailabilityDTO(BaseModel):
    available: bool

