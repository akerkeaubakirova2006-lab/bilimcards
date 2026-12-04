import logging
from typing import Literal

from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_workspace_user
from app.models.card import Card
from app.models.deck import Audience, Deck, SourceType
from app.models.user import User
from app.schemas.ai import DeckGenerationResponse
from app.services.document_service import document_service
from app.services.gemini_service import GeminiUnavailable, gemini_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/document", response_model=DeckGenerationResponse)
async def upload_document_and_generate(
    file: UploadFile = File(...),
    mode: Literal["academic", "kids", "language", "test", "professional"] = Form("academic"),
    language: Literal["ru", "kk", "en"] = Form("ru"),
    card_count: int = Form(10, ge=3, le=30),
    target_audience: Audience = Form(Audience.student),
    save_to_db: bool = Form(True),
    current_user: User = Depends(get_workspace_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        limit = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        content = await file.read(limit + 1)
        if len(content) > limit:
            raise HTTPException(status_code=413, detail=f"Максимальный размер файла — {settings.MAX_UPLOAD_SIZE_MB} МБ.")
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Загруженный файл пуст.",
            )

        extracted_text = await run_in_threadpool(document_service.extract_text, file.filename or "document.txt", content)
        if not extracted_text or len(extracted_text.strip()) < 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Не удалось извлечь текст из документа. Убедитесь, что файл не является отсканированным изображением и не пуст.",
            )

        base_title = (file.filename or "Конспект").rsplit(".", 1)[0].replace("_", " ").strip()
        generated_deck = await gemini_service.generate_cards_from_text(
            text=extracted_text,
            mode=mode,
            language=language,
            card_count=card_count,
            target_audience=target_audience.value,
            source_title=f"Конспект: {base_title}",
        )

        if not generated_deck.title:
            generated_deck.title = f"Конспект: {base_title}"

        if save_to_db and generated_deck.cards:
            ext = (file.filename or "").lower().rsplit(".", 1)[-1]
            src_type = SourceType.pdf if ext == "pdf" else (SourceType.docx if ext == "docx" else SourceType.ai)

            deck = Deck(
                user_id=current_user.id,
                title=generated_deck.title[:256],
                description=generated_deck.description,
                source_type=src_type,
                language=language[:10] or "ru",
                difficulty=2,
                audience=target_audience,
                is_public=False,
                card_count=len(generated_deck.cards),
            )
            db.add(deck)
            await db.flush()

            for idx, c in enumerate(generated_deck.cards):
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
            generated_deck.deck_id = deck.id
            generated_deck.saved = True

        return generated_deck

    except GeminiUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception:
        logger.exception("Document generation failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Не удалось обработать документ.",
        )
