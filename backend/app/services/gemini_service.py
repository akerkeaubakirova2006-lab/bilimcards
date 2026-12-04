import asyncio
import json
import logging
from typing import Optional, List
from google import genai
from google.genai import types
from app.core.config import settings
from app.schemas.ai import (
    DeckGenerationResponse,
    GeminiDeckPayload,
    GeneratedCard,
    QuizGenerationResponse,
)

logger = logging.getLogger(__name__)

LANG_NAMES = {
    "kk": "Kazakh (Қазақ тілі)",
    "ru": "Russian (Русский)",
    "en": "English",
}


class GeminiUnavailable(RuntimeError):
    pass


class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = None

    def _get_client(self) -> Optional[genai.Client]:
        if not self.client:
            api_key = getattr(settings, "GEMINI_API_KEY", None)
            if api_key and api_key != "your-gemini-api-key-here" and len(api_key) > 5:
                try:
                    self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=90_000))
                except Exception as e:
                    logger.warning("Gemini client initialization failed (%s)", type(e).__name__)
        return self.client

    def _candidate_models(self) -> List[str]:
        return [settings.GEMINI_MODEL]

    def _generate_sync(self, model_name: str, prompt: str, config: types.GenerateContentConfig) -> str:
        client = self._get_client()
        response = client.models.generate_content(
            model=model_name,
            contents=[prompt],
            config=config,
        )
        return response.text

    async def generate_cards_from_text(
        self,
        text: str,
        mode: str = "academic",
        language: str = "ru",
        card_count: int = 10,
        target_audience: str = "student",
        source_title: Optional[str] = None,
    ) -> DeckGenerationResponse:
        client = self._get_client()
        lang_label = LANG_NAMES.get(language, language)

        if client:
            system_instruction = (
                "You are an expert pedagogical AI specializing in spaced-repetition flashcards. "
                "Extract core definitions, facts, processes, and high-yield takeaways from the source material. "
                f"ALL output text (deck title, description, front, back, hint, example) MUST be written in {lang_label}."
            )

            if mode == "kids" or target_audience == "kids":
                system_instruction += (
                    " KIDS MODE ACTIVE: Use simple, friendly explanations, fun analogies, and helpful emojis."
                )
            if mode == "language":
                system_instruction += (
                    " LANGUAGE MODE: Front = term/phrase; Back = translation & meaning; include example sentence."
                )
            elif mode == "test":
                system_instruction += (
                    " TEST/Q&A MODE: Front = exam-style question; Back = concise, accurate answer."
                )

            prompt = f"""
Analyze the following study material and generate EXACTLY {card_count} unique, accurate flashcards.
Study Mode: {mode}
Target Audience: {target_audience}
Output Language: {lang_label}
Document Name Hint: {source_title or 'Study Notes'}

Material:
\"\"\"
{text[:18000]}
\"\"\"

Return a valid JSON object matching the schema, with:
- title: short clear title reflecting the actual document topic
- description: 1-sentence summary of what the deck covers
- target_audience: "{target_audience}"
- cards: list of {card_count} distinct flashcards (front, back, hint, example)
"""
            gen_config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=GeminiDeckPayload,
                temperature=0.25 if mode == "academic" else 0.5,
            )

            for model_name in self._candidate_models():
                try:
                    raw_text = await asyncio.to_thread(self._generate_sync, model_name, prompt, gen_config)
                    data = json.loads(raw_text)
                    payload = GeminiDeckPayload(**data)
                    unique = {}
                    for card in payload.cards:
                        card.front, card.back = card.front.strip(), card.back.strip()
                        if card.front and card.back:
                            unique.setdefault(" ".join(card.front.casefold().split()), card)
                    if len(unique) >= card_count:
                        return DeckGenerationResponse(
                            title=payload.title or source_title or "Учебный набор карточек",
                            description=payload.description,
                            target_audience=target_audience,
                            cards=list(unique.values())[:card_count],
                        )
                except Exception as e:
                    logger.warning("Gemini model %s failed (%s)", model_name, type(e).__name__)

        if not client:
            raise GeminiUnavailable("Для генерации требуется настроить ключ Gemini API.")
        raise GeminiUnavailable("Gemini не вернул запрошенный набор карточек. Повторите попытку или выберите меньше карточек.")

    async def translate_card(
        self,
        front: str,
        back: str,
        source_lang: str = "ru",
        target_lang: str = "kk",
    ) -> GeneratedCard:
        client = self._get_client()
        if not client:
            return GeneratedCard(front=front, back=back, hint=f"{source_lang} -> {target_lang}")
        prompt = f"""
Translate this educational flashcard from {source_lang} to {target_lang}.
Front: {front}
Back: {back}
Provide accurate natural phrasing, an example sentence, and a hint.
"""
        gen_config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=GeneratedCard,
            temperature=0.2,
        )
        for model_name in self._candidate_models():
            try:
                raw = await asyncio.to_thread(self._generate_sync, model_name, prompt, gen_config)
                return GeneratedCard(**json.loads(raw))
            except Exception as e:
                logger.warning(f"Translate failed on {model_name}: {e}")
        return GeneratedCard(front=front, back=back, hint=f"{source_lang} -> {target_lang}")

    async def generate_quiz(
        self,
        text: str,
        question_count: int = 5,
        language: str = "ru",
    ) -> QuizGenerationResponse:
        client = self._get_client()
        if not client:
            raise ValueError("Gemini API key is not configured for quiz generation.")
        prompt = f"""
Generate a multiple-choice quiz with {question_count} questions based on this study text in {language}.
Each question must have 4 options and the correct 0-based index.

Text:
{text[:10000]}
"""
        gen_config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=QuizGenerationResponse,
            temperature=0.3,
        )
        for model_name in self._candidate_models():
            try:
                raw = await asyncio.to_thread(self._generate_sync, model_name, prompt, gen_config)
                return QuizGenerationResponse(**json.loads(raw))
            except Exception as e:
                logger.warning(f"Quiz failed on {model_name}: {e}")
        raise RuntimeError("All Gemini models failed to generate quiz")


gemini_service = GeminiService()
