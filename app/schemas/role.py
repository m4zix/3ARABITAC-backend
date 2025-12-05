from typing import Optional
from pydantic import BaseModel


class Role(BaseModel):
    id: int
    role: str


class RoleCreate(BaseModel):
    role: str


class UpdateRole(BaseModel):
    role: Optional[str] = None
