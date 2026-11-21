from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class CardCreate(BaseModel):
    front: str
    back: str
    hint: str | None = None
    front_audio_url: str | None = None
    back_audio_url: str | None = None
    image_url: str | None = None
    extra_fields: dict | None = None
    position: int = 0


class CardUpdate(BaseModel):
    front: str | None = None
    back: str | None = None
    hint: str | None = None
    front_audio_url: str | None = None
    back_audio_url: str | None = None
    image_url: str | None = None
    extra_fields: dict | None = None
    position: int | None = None


class CardResponse(BaseModel):
    id: uuid.UUID
    deck_id: uuid.UUID
    front: str
    back: str
    hint: str | None = None
    front_audio_url: str | None = None
    back_audio_url: str | None = None
    image_url: str | None = None
    extra_fields: dict | None = None
    position: int
    created_at: datetime

    model_config = {"from_attributes": True}
