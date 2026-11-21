from fastapi import APIRouter
from app.api.v1.endpoints import auth, decks, cards, study, ai, upload

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(decks.router, prefix="/decks", tags=["Decks"])
api_router.include_router(cards.router, prefix="/cards", tags=["Cards"])
api_router.include_router(study.router, prefix="/study", tags=["Study & FSRS"])
api_router.include_router(ai.router, prefix="/ai", tags=["Gemini AI"])
api_router.include_router(upload.router, prefix="/upload", tags=["Document Processing"])
