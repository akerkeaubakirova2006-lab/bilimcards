from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class StudyMode(str, enum.Enum):
    classic = "classic"
    quiz = "quiz"
    match = "match"
    write = "write"
    cram = "cram"


class StudySession(Base):
    __tablename__ = "study_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    deck_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("decks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    mode: Mapped[StudyMode] = mapped_column(
        Enum(StudyMode, name="study_mode"), default=StudyMode.classic, nullable=False
    )
    cards_studied: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    correct_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # relationships
    user: Mapped["User"] = relationship("User", back_populates="study_sessions")  # noqa: F821
    deck: Mapped["Deck"] = relationship("Deck", back_populates="study_sessions")  # noqa: F821
    review_logs: Mapped[list["ReviewLog"]] = relationship("ReviewLog", back_populates="session", cascade="all, delete-orphan")  # noqa: F821
