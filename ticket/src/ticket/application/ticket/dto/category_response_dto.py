from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict, StringConstraints

class CategoryResponseDTO(BaseModel):
    id : str
    name : str
    description : str
    is_active : bool
    created_at : datetime
    updated_at : datetime

