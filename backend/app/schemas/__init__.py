from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.schemas.token import Token, TokenPayload
from app.schemas.deck import DeckCreate, DeckResponse, DeckUpdate
from app.schemas.card import CardCreate, CardResponse, CardUpdate
from app.schemas.ai import (
    GeneratedCard,
    DeckGenerationResponse,
    TextGenerationRequest,
    TranslateCardRequest,
    QuizGenerationResponse
)
from app.schemas.study import (
    ReviewCardRequest,
    ReviewCardResponse,
    StartStudySessionRequest,
    EndStudySessionRequest,
    StudyStatsResponse
)
