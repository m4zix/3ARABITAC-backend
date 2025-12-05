from pydantic import BaseModel


class TokenData(BaseModel):
    id: int
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str
