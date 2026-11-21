from datetime import datetime, timezone
from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.card import Card
from app.models.deck import Deck
from app.models.review_log import ReviewLog
from app.models.study_session import StudySession
from app.models.user import User
from app.models.user_streak import UserStreak
from app.schemas.study import (
    ReviewCardRequest,
    ReviewCardResponse,
    StartStudySessionRequest,
    EndStudySessionRequest,
    StudyStatsResponse
)
from app.services.fsrs_service import fsrs_service

router = APIRouter()

@router.post("/review", response_model=ReviewCardResponse)
async def review_card(
    review_in: ReviewCardRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch card
    card_res = await db.execute(select(Card).where(Card.id == review_in.card_id))
    card = card_res.scalars().first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    # Fetch last review for this card by user
    last_review_res = await db.execute(
        select(ReviewLog)
        .where(ReviewLog.card_id == card.id, ReviewLog.user_id == current_user.id)
        .order_by(ReviewLog.reviewed_at.desc())
    )
    last_review = last_review_res.scalars().first()

    is_new = last_review is None
    days_elapsed = 0.0
    current_stability = 0.0
    current_difficulty = 5.0

    if last_review:
        current_stability = last_review.stability or 0.0
        current_difficulty = last_review.difficulty or 5.0
        delta = datetime.utcnow() - last_review.reviewed_at.replace(tzinfo=None)
        days_elapsed = max(0.0, delta.total_seconds() / 86400.0)

    # Compute FSRS update
    stability, difficulty, retrievability, interval_days, next_date = fsrs_service.schedule_review(
        rating=review_in.rating,
        days_elapsed=days_elapsed,
        current_stability=current_stability,
        current_difficulty=current_difficulty,
        is_new=is_new
    )

    # Award XP: 10 base + 5 for Easy
    xp_earned = 10 if review_in.rating == 3 else (15 if review_in.rating == 4 else 5)
    current_user.xp = (current_user.xp or 0) + xp_earned
    current_user.level = max(1, (current_user.xp // 100) + 1)

    # Log review
    log = ReviewLog(
        card_id=card.id,
        user_id=current_user.id,
        rating=review_in.rating,
        stability=stability,
        difficulty=difficulty,
        retrievability=retrievability,
        interval_days=interval_days,
        reviewed_at=datetime.utcnow()
    )
    db.add(log)
    await db.commit()

    return ReviewCardResponse(
        card_id=card.id,
        rating=review_in.rating,
        interval_days=interval_days,
        stability=stability,
        difficulty=difficulty,
        retrievability=retrievability,
        next_review_date=next_date,
        xp_earned=xp_earned
    )

@router.get("/due-cards/{deck_id}")
async def get_due_cards(
    deck_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch all cards for deck
    cards_res = await db.execute(select(Card).where(Card.deck_id == deck_id))
    all_cards = cards_res.scalars().all()
    # For MVP, return cards for study
    return all_cards

@router.get("/stats", response_model=StudyStatsResponse)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Count reviews
    count_res = await db.execute(
        select(func.count(ReviewLog.id)).where(ReviewLog.user_id == current_user.id)
    )
    total_reviews = count_res.scalar() or 0

    return StudyStatsResponse(
        total_cards_studied=total_reviews,
        cards_due_today=15,
        current_streak=3,
        xp=current_user.xp or 50,
        level=current_user.level or 1,
        retention_rate=0.88
    )
