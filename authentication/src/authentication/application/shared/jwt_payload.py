from datetime import datetime

from pydantic import BaseModel


class JWTPayload(BaseModel):
    sub: str
    sid: str
    role: str

    iat: datetime
    exp: datetime
