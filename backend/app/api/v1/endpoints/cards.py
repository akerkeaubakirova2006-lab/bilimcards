from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.deps import get_workspace_user
from app.models.card import Card
from app.models.deck import Deck
from app.models.user import User
from app.schemas.card import CardCreate, CardResponse, CardUpdate

router = APIRouter()


@router.get("/deck/{deck_id}", response_model=List[CardResponse])
async def get_deck_cards(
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

    query = select(Card).where(Card.deck_id == deck_id).order_by(Card.position.asc(), Card.created_at.asc())
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/deck/{deck_id}", response_model=CardResponse, status_code=status.HTTP_201_CREATED)
async def create_card(
    deck_id: UUID,
    card_in: CardCreate,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    deck_res = await db.execute(select(Deck).where(Deck.id == deck_id, Deck.user_id == current_user.id))
    deck = deck_res.scalars().first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found or access denied")

    count_res = await db.execute(select(func.count(Card.id)).where(Card.deck_id == deck_id))
    next_pos = count_res.scalar() or 0

    card = Card(
        deck_id=deck_id,
        front=card_in.front,
        back=card_in.back,
        hint=card_in.hint,
        front_audio_url=card_in.front_audio_url,
        back_audio_url=card_in.back_audio_url,
        image_url=card_in.image_url,
        extra_fields=card_in.extra_fields or {},
        position=card_in.position if card_in.position else next_pos,
    )
    db.add(card)
    deck.card_count = next_pos + 1
    await db.commit()
    await db.refresh(card)
    return card


@router.post("/deck/{deck_id}/batch", response_model=List[CardResponse], status_code=status.HTTP_201_CREATED)
async def create_cards_batch(
    deck_id: UUID,
    cards_in: List[CardCreate],
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    deck_res = await db.execute(select(Deck).where(Deck.id == deck_id, Deck.user_id == current_user.id))
    deck = deck_res.scalars().first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found or access denied")

    count_res = await db.execute(select(func.count(Card.id)).where(Card.deck_id == deck_id))
    start_pos = count_res.scalar() or 0

    created_cards = []
    for idx, c in enumerate(cards_in):
        card = Card(
            deck_id=deck_id,
            front=c.front,
            back=c.back,
            hint=c.hint,
            position=start_pos + idx,
            extra_fields=c.extra_fields or {},
        )
        db.add(card)
        created_cards.append(card)

    deck.card_count = start_pos + len(cards_in)
    await db.commit()
    for card in created_cards:
        await db.refresh(card)
    return created_cards


@router.put("/{card_id}", response_model=CardResponse)
async def update_card(
    card_id: UUID,
    card_in: CardUpdate,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Card).join(Deck).where(Card.id == card_id, Deck.user_id == current_user.id)
    result = await db.execute(query)
    card = result.scalars().first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found or access denied")

    update_data = card_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(card, field, value)

    await db.commit()
    await db.refresh(card)
    return card


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_card(
    card_id: UUID,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Card).join(Deck).where(Card.id == card_id, Deck.user_id == current_user.id)
    result = await db.execute(query)
    card = result.scalars().first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    deck_res = await db.execute(select(Deck).where(Deck.id == card.deck_id))
    deck = deck_res.scalars().first()
    if deck and deck.card_count and deck.card_count > 0:
        deck.card_count -= 1

    await db.delete(card)
    await db.commit()
    return None
