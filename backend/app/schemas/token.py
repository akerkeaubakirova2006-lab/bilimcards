from __future__ import annotations

from pydantic import BaseModel


class TokenPayload(BaseModel):
    sub: str
    exp: int | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

Token = TokenResponse


class LoginRequest(BaseModel):
    email: str
    password: str
