from pydantic import BaseModel


class MessageOut(BaseModel):
    message: str


class TokenActionResponse(BaseModel):
    message: str
    access_token: str
    token_type: str = "bearer"

