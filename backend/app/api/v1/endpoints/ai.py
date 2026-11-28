from fastapi import APIRouter, Depends, HTTPException, status
from app.core.deps import get_current_user, get_optional_current_user
from app.models.user import User
from app.schemas.ai import (
    DeckGenerationResponse,
    GeneratedCard,
    TextGenerationRequest,
    TranslateCardRequest,
    QuizGenerationResponse
)
from app.services.gemini_service import gemini_service

router = APIRouter()

@router.post("/generate-cards", response_model=DeckGenerationResponse)
async def generate_cards_from_text(
    req: TextGenerationRequest,
    current_user: User | None = Depends(get_optional_current_user)
):
    try:
        deck_data = await gemini_service.generate_cards_from_text(
            text=req.text,
            mode=req.mode,
            language=req.language,
            card_count=req.card_count,
            target_audience=req.target_audience
        )
        return deck_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gemini AI generation error: {str(e)}"
        )

@router.post("/translate", response_model=GeneratedCard)
async def translate_card(
    req: TranslateCardRequest,
    current_user: User | None = Depends(get_optional_current_user)
):
    try:
        translated = await gemini_service.translate_card(
            front=req.front,
            back=req.back,
            source_lang=req.source_lang,
            target_lang=req.target_lang
        )
        return translated
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Translation error: {str(e)}"
        )

@router.post("/generate-quiz", response_model=QuizGenerationResponse)
async def generate_quiz(
    req: TextGenerationRequest,
    current_user: User | None = Depends(get_optional_current_user)
):
    try:
        quiz = await gemini_service.generate_quiz(
            text=req.text,
            question_count=min(10, req.card_count),
            language=req.language
        )
        return quiz
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Quiz generation error: {str(e)}"
        )
