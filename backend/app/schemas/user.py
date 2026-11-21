from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


# ── Request ──────────────────────────────────────────────
class UserCreate(BaseModel):
    email: str = Field(..., max_length=320)
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.student
    preferred_language: str = "en"
    is_kids_mode: bool = False


class UserUpdate(BaseModel):
    username: str | None = None
    preferred_language: str | None = None
    is_kids_mode: bool | None = None


class UserSettingsUpdate(BaseModel):
    settings: dict


# ── Response ─────────────────────────────────────────────
class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    username: str
    role: UserRole
    is_kids_mode: bool
    preferred_language: str
    xp: int
    level: int
    settings: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
