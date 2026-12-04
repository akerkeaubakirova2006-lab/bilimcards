from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_optional_current_user, get_workspace_user
from app.models.card import Card
from app.models.deck import Audience, Deck, SourceType
from app.models.user import User
from app.schemas.ai import (
    DeckGenerationResponse,
    GeneratedCard,
    QuizGenerationResponse,
    TextGenerationRequest,
    TranslateCardRequest,
)
from app.services.gemini_service import GeminiUnavailable, gemini_service

router = APIRouter()


@router.post("/generate-cards", response_model=DeckGenerationResponse)
async def generate_cards_from_text(
    req: TextGenerationRequest,
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        deck_data = await gemini_service.generate_cards_from_text(
            text=req.text,
            mode=req.mode,
            language=req.language,
            card_count=req.card_count,
            target_audience=req.target_audience,
            source_title=req.title,
        )

        if req.save_to_db and deck_data.cards:
            aud_enum = Audience.kids if req.target_audience == "kids" else Audience.student
            deck = Deck(
                user_id=current_user.id,
                title=(req.title or deck_data.title)[:256],
                description=deck_data.description,
                source_type=SourceType.ai,
                language=req.language[:10] or "ru",
                difficulty=2,
                audience=aud_enum,
                is_public=False,
                card_count=len(deck_data.cards),
            )
            db.add(deck)
            await db.flush()

            for idx, c in enumerate(deck_data.cards):
                extra = {}
                if c.example:
                    extra["example"] = c.example
                if c.explanation:
                    extra["explanation"] = c.explanation
                db.add(
                    Card(
                        deck_id=deck.id,
                        front=c.front,
                        back=c.back,
                        hint=c.hint,
                        extra_fields=extra or None,
                        position=idx,
                    )
                )
            await db.commit()
            deck_data.deck_id = deck.id
            deck_data.saved = True

        return deck_data
    except GeminiUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gemini AI generation error: {str(e)}",
        )


@router.post("/translate", response_model=GeneratedCard)
async def translate_card(
    req: TranslateCardRequest,
    current_user: User | None = Depends(get_optional_current_user),
):
    try:
        return await gemini_service.translate_card(
            front=req.front,
            back=req.back,
            source_lang=req.source_lang,
            target_lang=req.target_lang,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Translation error: {str(e)}",
        )


@router.post("/generate-quiz", response_model=QuizGenerationResponse)
async def generate_quiz(
    req: TextGenerationRequest,
    current_user: User | None = Depends(get_optional_current_user),
):
    try:
        return await gemini_service.generate_quiz(
            text=req.text,
            question_count=min(10, req.card_count),
            language=req.language,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Quiz generation error: {str(e)}",
        )
