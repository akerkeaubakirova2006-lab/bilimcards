from datetime import date, datetime, timedelta, timezone
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.deps import get_workspace_user
from app.models.card import Card
from app.models.deck import Deck
from app.models.review_log import ReviewLog
from app.models.study_session import StudyMode, StudySession
from app.models.user import User
from app.models.user_streak import UserStreak
from app.schemas.card import CardResponse
from app.schemas.study import ReviewCardRequest, ReviewCardResponse, StudyStatsResponse
from app.services.fsrs_service import fsrs_service

router = APIRouter()


class KidsRewardRequest(BaseModel):
    xp: int = 20
    city: str = "Алматы"


async def _get_due_cards_for_user(db: AsyncSession, user: User) -> List[Card]:
    """Compute exact list of cards currently due for review across user's decks."""
    decks_res = await db.execute(select(Deck.id).where(Deck.user_id == user.id))
    deck_ids = list(decks_res.scalars().all())
    if not deck_ids:
        return []

    cards_res = await db.execute(
        select(Card)
        .where(Card.deck_id.in_(deck_ids))
        .order_by(Card.deck_id, Card.position.asc(), Card.created_at.asc())
    )
    all_cards = list(cards_res.scalars().all())
    if not all_cards:
        return []

    logs_res = await db.execute(
        select(ReviewLog)
        .where(ReviewLog.user_id == user.id)
        .order_by(ReviewLog.reviewed_at.desc())
    )
    latest_by_card = {}
    for log in logs_res.scalars().all():
        if log.card_id not in latest_by_card:
            latest_by_card[log.card_id] = log

    now = datetime.now(timezone.utc)
    due_cards: List[Card] = []
    for card in all_cards:
        last_log = latest_by_card.get(card.id)
        if not last_log:
            due_cards.append(card)
        else:
            reviewed_at = last_log.reviewed_at
            if reviewed_at.tzinfo is None:
                reviewed_at = reviewed_at.replace(tzinfo=timezone.utc)
            next_due = reviewed_at + timedelta(days=max(1, last_log.interval_days))
            if next_due <= now:
                due_cards.append(card)

    return due_cards


async def _get_or_create_session(db: AsyncSession, user_id: UUID, deck_id: UUID) -> StudySession:
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    res = await db.execute(
        select(StudySession)
        .where(
            StudySession.user_id == user_id,
            StudySession.deck_id == deck_id,
            StudySession.started_at >= today_start,
        )
        .order_by(StudySession.started_at.desc())
    )
    session = res.scalars().first()
    if not session:
        session = StudySession(
            user_id=user_id,
            deck_id=deck_id,
            mode=StudyMode.classic,
            cards_studied=0,
            correct_count=0,
            xp_earned=0,
            duration_seconds=0,
        )
        db.add(session)
        await db.flush()
    return session


async def _update_streak(db: AsyncSession, user_id: UUID) -> int:
    res = await db.execute(select(UserStreak).where(UserStreak.user_id == user_id))
    streak = res.scalars().first()
    today = date.today()
    if not streak:
        streak = UserStreak(
            user_id=user_id,
            current_streak=1,
            longest_streak=1,
            last_study_date=today,
        )
        db.add(streak)
        return 1

    if streak.last_study_date == today:
        return streak.current_streak
    elif streak.last_study_date == today - timedelta(days=1):
        streak.current_streak += 1
    else:
        streak.current_streak = 1

    streak.longest_streak = max(streak.longest_streak, streak.current_streak)
    streak.last_study_date = today
    return streak.current_streak


@router.post("/review", response_model=ReviewCardResponse)
async def review_card(
    review_in: ReviewCardRequest,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    card_res = await db.execute(select(Card).where(Card.id == review_in.card_id))
    card = card_res.scalars().first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    deck = await db.get(Deck, card.deck_id)
    if not deck or (deck.user_id != current_user.id and not deck.is_public):
        raise HTTPException(status_code=403, detail="Access denied")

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
        reviewed_at = last_review.reviewed_at
        if reviewed_at.tzinfo is None:
            reviewed_at = reviewed_at.replace(tzinfo=timezone.utc)
        delta = datetime.now(timezone.utc) - reviewed_at
        days_elapsed = max(0.0, delta.total_seconds() / 86400.0)

    stability, difficulty, retrievability, interval_days, next_date = fsrs_service.schedule_review(
        rating=review_in.rating,
        days_elapsed=days_elapsed,
        current_stability=current_stability,
        current_difficulty=current_difficulty,
        is_new=is_new,
    )

    xp_earned = 10 if review_in.rating == 3 else (15 if review_in.rating == 4 else 5)
    current_user.xp = (current_user.xp or 0) + xp_earned
    current_user.level = max(1, (current_user.xp // 100) + 1)

    session = await _get_or_create_session(db, current_user.id, card.deck_id)
    session.cards_studied += 1
    if review_in.rating >= 3:
        session.correct_count += 1
    session.xp_earned += xp_earned
    session.ended_at = datetime.now(timezone.utc)

    log = ReviewLog(
        card_id=card.id,
        session_id=session.id,
        user_id=current_user.id,
        rating=review_in.rating,
        stability=stability,
        difficulty=difficulty,
        retrievability=retrievability,
        interval_days=interval_days,
        reviewed_at=datetime.now(timezone.utc),
    )
    db.add(log)
    await _update_streak(db, current_user.id)
    await db.commit()

    return ReviewCardResponse(
        card_id=card.id,
        rating=review_in.rating,
        interval_days=interval_days,
        stability=stability,
        difficulty=difficulty,
        retrievability=retrievability,
        next_review_date=next_date,
        xp_earned=xp_earned,
    )


@router.get("/due", response_model=List[CardResponse])
async def get_all_due_cards(
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    """Returns exact list of cards currently due across the user's decks."""
    return await _get_due_cards_for_user(db, current_user)


@router.get("/due-cards/{deck_id}", response_model=List[CardResponse])
async def get_due_cards(
    deck_id: UUID,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    deck_res = await db.execute(select(Deck).where(Deck.id == deck_id))
    deck = deck_res.scalars().first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    if deck.user_id != current_user.id and not deck.is_public:
        raise HTTPException(status_code=403, detail="Access denied")

    cards_res = await db.execute(
        select(Card).where(Card.deck_id == deck_id).order_by(Card.position.asc(), Card.created_at.asc())
    )
    return cards_res.scalars().all()


@router.get("/stats", response_model=StudyStatsResponse)
async def get_user_stats(
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    count_res = await db.execute(
        select(func.count(ReviewLog.id)).where(ReviewLog.user_id == current_user.id)
    )
    total_reviews = count_res.scalar() or 0

    good_res = await db.execute(
        select(func.count(ReviewLog.id)).where(
            ReviewLog.user_id == current_user.id,
            ReviewLog.rating >= 3,
        )
    )
    good_reviews = good_res.scalar() or 0
    retention = round(good_reviews / total_reviews, 2) if total_reviews > 0 else 1.0

    due_cards = await _get_due_cards_for_user(db, current_user)

    streak_res = await db.execute(select(UserStreak).where(UserStreak.user_id == current_user.id))
    streak = streak_res.scalars().first()

    return StudyStatsResponse(
        total_cards_studied=total_reviews,
        cards_due_today=len(due_cards),
        current_streak=streak.current_streak if streak else 0,
        xp=current_user.xp or 0,
        level=current_user.level or 1,
        retention_rate=retention,
    )


@router.post("/kids-reward")
async def award_kids_xp(
    payload: KidsRewardRequest,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    gained = max(5, min(100, payload.xp))
    current_user.xp = (current_user.xp or 0) + gained
    current_user.level = max(1, (current_user.xp // 100) + 1)
    await _update_streak(db, current_user.id)
    await db.commit()
    return {"xp": current_user.xp, "level": current_user.level, "gained": gained}
