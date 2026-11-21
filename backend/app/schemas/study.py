from typing import Optional, List
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

class ReviewCardRequest(BaseModel):
    card_id: UUID
    rating: int = Field(..., ge=1, le=4, description="1=Again, 2=Hard, 3=Good, 4=Easy")
    time_spent_ms: Optional[int] = 0

class ReviewCardResponse(BaseModel):
    card_id: UUID
    rating: int
    interval_days: int
    stability: float
    difficulty: float
    retrievability: float
    next_review_date: datetime
    xp_earned: int

class StartStudySessionRequest(BaseModel):
    deck_id: UUID
    mode: str = Field("flashcard", description="flashcard, quiz, match, write")

class EndStudySessionRequest(BaseModel):
    session_id: UUID
    cards_studied: int
    correct_count: int
    duration_seconds: int

class StudyStatsResponse(BaseModel):
    total_cards_studied: int
    cards_due_today: int
    current_streak: int
    xp: int
    level: int
    retention_rate: float
