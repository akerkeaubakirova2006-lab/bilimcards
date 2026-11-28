from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from app.core.deps import get_optional_current_user
from app.models.user import User
from app.schemas.ai import DeckGenerationResponse
from app.services.document_service import document_service
from app.services.gemini_service import gemini_service

router = APIRouter()

@router.post("/document", response_model=DeckGenerationResponse)
async def upload_document_and_generate(
    file: UploadFile = File(...),
    mode: str = Form("academic"),
    language: str = Form("ru"),
    card_count: int = Form(10),
    target_audience: str = Form("student"),
    current_user: User | None = Depends(get_optional_current_user)
):
    try:
        content = await file.read()
        extracted_text = document_service.extract_text(file.filename, content)
        if not extracted_text or len(extracted_text.strip()) < 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not extract readable text from document. Ensure file is not scanned image or empty."
            )

        # Generate flashcards via Gemini
        generated_deck = await gemini_service.generate_cards_from_text(
            text=extracted_text,
            mode=mode,
            language=language,
            card_count=card_count,
            target_audience=target_audience
        )

        if not generated_deck.title or generated_deck.title == "Обучающий набор (Fallback)":
            base_title = file.filename.rsplit(".", 1)[0]
            generated_deck.title = f"Конспект: {base_title}"

        return generated_deck

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process document: {str(e)}"
        )
