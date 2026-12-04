from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.deps import get_workspace_user
from app.models.card import Card
from app.models.deck import Deck
from app.models.user import User
from app.schemas.deck import DeckCreate, DeckResponse, DeckUpdate
from app.services.seed_service import ensure_public_library

router = APIRouter()


@router.get("", response_model=List[DeckResponse])
async def get_my_decks(
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Deck)
        .where(Deck.user_id == current_user.id)
        .order_by(Deck.created_at.desc())
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/public", response_model=List[DeckResponse])
async def get_public_decks(
    language: Optional[str] = Query(None),
    audience: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    await ensure_public_library(db)
    query = select(Deck).where(Deck.is_public == True)
    if language:
        query = query.where(Deck.language == language)
    if audience:
        query = query.where(Deck.audience == audience)
    if search:
        query = query.where(Deck.title.ilike(f"%{search}%"))

    query = query.order_by(Deck.created_at.desc()).limit(50)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("", response_model=DeckResponse, status_code=status.HTTP_201_CREATED)
async def create_deck(
    deck_in: DeckCreate,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    deck = Deck(
        user_id=current_user.id,
        title=deck_in.title,
        description=deck_in.description,
        source_type=deck_in.source_type or "manual",
        language=deck_in.language or "ru",
        difficulty=deck_in.difficulty or 1,
        audience=deck_in.audience or "student",
        is_public=deck_in.is_public or False,
        card_count=len(deck_in.cards),
        metadata_=deck_in.metadata_,
    )
    db.add(deck)
    await db.flush()
    for position, card in enumerate(deck_in.cards):
        db.add(Card(deck_id=deck.id, position=position, **card.model_dump(exclude={"position"})))
    await db.commit()
    await db.refresh(deck)
    return deck


@router.get("/{deck_id}", response_model=DeckResponse)
async def get_deck(
    deck_id: UUID,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Deck).where(Deck.id == deck_id)
    result = await db.execute(query)
    deck = result.scalars().first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    if deck.user_id != current_user.id and not deck.is_public:
        raise HTTPException(status_code=403, detail="Not authorized to access this deck")
    return deck


@router.put("/{deck_id}", response_model=DeckResponse)
async def update_deck(
    deck_id: UUID,
    deck_in: DeckUpdate,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Deck).where(Deck.id == deck_id, Deck.user_id == current_user.id)
    result = await db.execute(query)
    deck = result.scalars().first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found or not owned by user")

    update_data = deck_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(deck, field, value)

    await db.commit()
    await db.refresh(deck)
    return deck


@router.delete("/{deck_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deck(
    deck_id: UUID,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Deck).where(Deck.id == deck_id, Deck.user_id == current_user.id)
    result = await db.execute(query)
    deck = result.scalars().first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")

    await db.delete(deck)
    await db.commit()
    return None
