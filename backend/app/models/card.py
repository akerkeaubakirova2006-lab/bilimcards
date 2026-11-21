from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Card(Base):
    __tablename__ = "cards"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    deck_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("decks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    front: Mapped[str] = mapped_column(Text, nullable=False)
    back: Mapped[str] = mapped_column(Text, nullable=False)
    hint: Mapped[str | None] = mapped_column(Text, default=None)
    front_audio_url: Mapped[str | None] = mapped_column(String(512), default=None)
    back_audio_url: Mapped[str | None] = mapped_column(String(512), default=None)
    image_url: Mapped[str | None] = mapped_column(String(512), default=None)
    extra_fields: Mapped[dict | None] = mapped_column(JSONB, default=None)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # relationships
    deck: Mapped["Deck"] = relationship("Deck", back_populates="cards")  # noqa: F821
    review_logs: Mapped[list["ReviewLog"]] = relationship("ReviewLog", back_populates="card", cascade="all, delete-orphan")  # noqa: F821
