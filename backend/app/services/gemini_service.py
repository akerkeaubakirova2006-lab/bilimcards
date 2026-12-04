import asyncio
import json
import logging
import re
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


class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = None

    def _get_client(self) -> Optional[genai.Client]:
        if not self.client:
            api_key = getattr(settings, "GEMINI_API_KEY", None)
            if api_key and api_key != "your-gemini-api-key-here" and len(api_key) > 5:
                try:
                    self.client = genai.Client(api_key=api_key)
                except Exception as e:
                    logger.warning(f"Failed to init Gemini client: {e}")
        return self.client

    def _candidate_models(self) -> List[str]:
        configured = getattr(settings, "GEMINI_MODEL", "gemini-3.8-flash")
        candidates = [
            configured,
            "gemini-3.8-flash",
            "gemini-3.7-flash",
            "gemini-3.6-flash",
            "gemini-3.5-flash",
            "gemini-3.5-flash-lite",
        ]
        # Preserve order, deduplicate
        seen = set()
        unique = []
        for m in candidates:
            if m and m not in seen:
                seen.add(m)
                unique.append(m)
        return unique

    def _generate_sync(self, model_name: str, prompt: str, config: types.GenerateContentConfig) -> str:
        client = self._get_client()
        response = client.models.generate_content(
            model=model_name,
            contents=[prompt],
            config=config,
        )
        return response.text

    def _fallback_extract_cards(
        self,
        text: str,
        card_count: int,
        language: str,
        target_audience: str,
        source_title: Optional[str] = None,
    ) -> DeckGenerationResponse:
        """Extract cards directly from the user's actual text when AI API is unavailable."""
        extracted_cards: List[GeneratedCard] = []
        seen_fronts = set()

        # 1. Try explicit term — definition / term: definition lines
        lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if len(line.strip()) > 12]
        for line in lines:
            clean = line.lstrip("•-*0123456789.) ")
            for sep in (" — ", " – ", " - ", ": "):
                if sep in clean:
                    left, right = clean.split(sep, 1)
                    left, right = left.strip(), right.strip()
                    if 2 <= len(left) <= 90 and len(right) >= 8 and left.lower() not in seen_fronts:
                        seen_fronts.add(left.lower())
                        extracted_cards.append(
                            GeneratedCard(
                                front=left,
                                back=right[:400],
                                hint="Извлечено из конспекта",
                                language=language,
                            )
                        )
                        break
            if len(extracted_cards) >= card_count:
                break

        # 2. Fill remaining cards from substantive sentences in the document
        if len(extracted_cards) < card_count:
            normalized = re.sub(r"\s+", " ", text).strip()
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", normalized) if len(s.strip()) > 25]
            for idx, sent in enumerate(sentences):
                if len(extracted_cards) >= card_count:
                    break
                words = sent.split()
                if len(words) < 4:
                    continue
                topic_chunk = " ".join(words[: min(5, len(words))]).rstrip(",:;")
                front = f"Поясните тезис #{idx + 1}: «{topic_chunk}...»"
                if language == "kk":
                    front = f"Түсіндіріңіз #{idx + 1}: «{topic_chunk}...»"
                elif language == "en":
                    front = f"Explain point #{idx + 1}: «{topic_chunk}...»"
                if front.lower() not in seen_fronts:
                    seen_fronts.add(front.lower())
                    extracted_cards.append(
                        GeneratedCard(
                            front=front,
                            back=sent[:400],
                            hint="Ключевой фрагмент материала",
                            language=language,
                        )
                    )

        title = source_title or "Конспект: Учебные карточки"
        return DeckGenerationResponse(
            title=title,
            description=f"Создано {len(extracted_cards)} карточек на основе загруженного материала.",
            target_audience=target_audience,
            cards=extracted_cards[:card_count],
        )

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
            elif mode == "language":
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
                    if len(payload.cards) == card_count and len({c.front.strip().casefold() for c in payload.cards}) == card_count and all(c.front.strip() and c.back.strip() for c in payload.cards):
                        return DeckGenerationResponse(
                            title=payload.title or source_title or "Учебный набор карточек",
                            description=payload.description,
                            target_audience=payload.target_audience or target_audience,
                            cards=payload.cards[:card_count],
                        )
                except Exception as e:
                    logger.warning(f"Gemini model {model_name} failed: {e}")

        raise RuntimeError('Gemini недоступен: проверьте API-ключ, модель и квоту.')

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
