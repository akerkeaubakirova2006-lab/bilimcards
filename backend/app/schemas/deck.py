from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import AliasChoices, BaseModel, Field

from app.models.deck import Audience, SourceType
from app.schemas.card import CardCreate


class DeckCreate(BaseModel):
    title: str = Field(..., max_length=256)
    description: str | None = None
    source_type: SourceType = SourceType.manual
    language: str = "en"
    difficulty: int = Field(1, ge=1, le=5)
    audience: Audience = Audience.student
    is_public: bool = False
    metadata_: dict | None = Field(None, alias="metadata")
    cards: list[CardCreate] = Field(default_factory=list)


class DeckUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    language: str | None = None
    difficulty: int | None = Field(None, ge=1, le=5)
    audience: Audience | None = None
    is_public: bool | None = None


class DeckResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: str | None = None
    source_type: SourceType
    language: str
    difficulty: int
    audience: Audience
    is_public: bool
    card_count: int
    metadata_: dict | None = Field(None, validation_alias=AliasChoices("metadata_", "metadata"), serialization_alias="metadata")
    created_at: datetime

    model_config = {"from_attributes": True, "populate_by_name": True}
