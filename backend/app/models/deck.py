from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Boolean, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SourceType(str, enum.Enum):
    manual = "manual"
    pdf = "pdf"
    docx = "docx"
    ai = "ai"
    import_ = "import"


class Audience(str, enum.Enum):
    kids = "kids"
    student = "student"
    adult = "adult"


class Deck(Base):
    __tablename__ = "decks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, default=None)
    source_type: Mapped[SourceType] = mapped_column(
        Enum(SourceType, name="source_type"), default=SourceType.manual, nullable=False
    )
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    difficulty: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    audience: Mapped[Audience] = mapped_column(
        Enum(Audience, name="audience"), default=Audience.student, nullable=False
    )
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    card_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB, default=None)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # relationships
    owner: Mapped["User"] = relationship("User", back_populates="decks")  # noqa: F821
    cards: Mapped[list["Card"]] = relationship("Card", back_populates="deck", cascade="all, delete-orphan")  # noqa: F821
    study_sessions: Mapped[list["StudySession"]] = relationship("StudySession", back_populates="deck", cascade="all, delete-orphan")  # noqa: F821
