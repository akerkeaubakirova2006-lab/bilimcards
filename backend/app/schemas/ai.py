from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field


class GeneratedCard(BaseModel):
    front: str = Field(..., description="Front side: question, word, or term")
    back: str = Field(..., description="Back side: answer, definition, or translation")
    hint: Optional[str] = Field(None, description="Helpful hint or mnemonic")
    explanation: Optional[str] = Field(None, description="Detailed explanation or context")
    example: Optional[str] = Field(None, description="Example sentence or use case")
    language: Optional[str] = Field(None, description="Target language (kk, en, ru)")


class GeminiDeckPayload(BaseModel):
    title: str = Field(..., description="Concise descriptive title for the deck")
    description: str = Field(..., description="Brief description of deck content")
    target_audience: str = Field("student", description="kids, student, or adult")
    cards: List[GeneratedCard] = Field(default_factory=list)


class DeckGenerationResponse(GeminiDeckPayload):
    deck_id: Optional[UUID] = None
    saved: bool = False


class TextGenerationRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Source study notes or text")
    mode: str = Field("academic", description="academic, kids, professional, language, test")
    language: str = Field("ru", description="Target card language: kk, ru, en, multi")
    card_count: int = Field(10, ge=3, le=50, description="Target number of flashcards")
    target_audience: str = Field("student", description="kids, student, adult")
    title: Optional[str] = None
    save_to_db: bool = True


class TranslateCardRequest(BaseModel):
    front: str
    back: str
    source_lang: str = "ru"
    target_lang: str = "kk"


class QuizQuestion(BaseModel):
    question: str
    options: List[str]
    correct_index: int
    explanation: Optional[str] = None


class QuizGenerationResponse(BaseModel):
    title: str
    questions: List[QuizQuestion]
