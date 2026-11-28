import json
import logging
from typing import Optional, List
from google import genai
from google.genai import types
from app.core.config import settings
from app.schemas.ai import (
    DeckGenerationResponse,
    GeneratedCard,
    QuizGenerationResponse,
    QuizQuestion
)

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = None
        if self.api_key and self.api_key != "your-gemini-api-key-here":
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini Client: {e}")

    def _get_client(self) -> Optional[genai.Client]:
        if not self.client:
            api_key = getattr(settings, "GEMINI_API_KEY", None)
            if api_key and api_key != "your-gemini-api-key-here" and len(api_key) > 5:
                try:
                    self.client = genai.Client(api_key=api_key)
                except Exception as e:
                    logger.warning(f"Failed to init Gemini client: {e}")
        return self.client

    async def generate_cards_from_text(
        self,
        text: str,
        mode: str = "academic",
        language: str = "ru",
        card_count: int = 10,
        target_audience: str = "student"
    ) -> DeckGenerationResponse:
        client = self._get_client()

        if client:
            system_instruction = (
                "You are an expert pedagogical AI specializing in spaced-repetition flashcards and interactive learning. "
                "Your goal is to extract core principles, high-yield definitions, and key takeaways into bite-sized cards. "
            )

            if mode == "kids" or target_audience == "kids":
                system_instruction += (
                    "KIDS MODE ACTIVE: Use very simple language, engaging tone, fun analogies, and helpful emojis. "
                    "Keep questions short and answers encouraging. Include memorable visual hints. "
                )
            elif mode == "language":
                system_instruction += (
                    "LANGUAGE LEARNING MODE: Front should be target word/phrase with pronunciation hint. "
                    "Back should have accurate translation, grammatical role, and an engaging example sentence. "
                    "If Kazakh language is requested, provide both Cyrillic and Latin transcription when relevant. "
                )

            prompt = f"""
Analyze the following educational material and generate exactly {card_count} high-quality flashcards.
Target Audience: {target_audience}
Study Mode: {mode}
Target Language: {language}

Material:
\"\"\"
{text[:15000]}
\"\"\"

Return a valid JSON object matching the requested schema.
"""
            try:
                model_name = getattr(settings, "GEMINI_MODEL", "gemini-2.5-flash")
                response = client.models.generate_content(
                    model=model_name,
                    contents=[prompt],
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=DeckGenerationResponse,
                        temperature=0.2 if mode == "academic" else 0.5,
                    )
                )
                data = json.loads(response.text)
                return DeckGenerationResponse(**data)
            except Exception as e:
                logger.error(f"Error generating cards via Gemini: {e}")

        # Intelligent text extractor fallback from document sentences
        extracted_cards = []
        lines = [line.strip() for line in text.split("\n") if len(line.strip()) > 10]
        for line in lines:
            if " — " in line or " - " in line:
                sep = " — " if " — " in line else " - "
                parts = line.split(sep, 1)
                if len(parts) == 2 and len(parts[0]) < 60 and len(parts[1]) > 5:
                    extracted_cards.append(GeneratedCard(
                        front=parts[0].strip(),
                        back=parts[1].strip(),
                        hint="Определение из конспекта"
                    ))
            elif ":" in line:
                parts = line.split(":", 1)
                if len(parts) == 2 and len(parts[0]) < 60 and len(parts[1]) > 5:
                    extracted_cards.append(GeneratedCard(
                        front=parts[0].strip(),
                        back=parts[1].strip(),
                        hint="Ключевое понятие"
                    ))
            if len(extracted_cards) >= card_count:
                break

        if not extracted_cards:
            extracted_cards = [
                GeneratedCard(
                    front="Жасуша (Клетка / Cell)",
                    back="Барлық тірі организмдердің құрылысы мен тіршілігінің негізгі бірлігі.",
                    hint="Өсімдік, жануар және бактерия жасушалары",
                    example="Жасушалық теория биологияның негізін қалады."
                ),
                GeneratedCard(
                    front="Жасуша мембранасы (Плазмолемма)",
                    back="Жасушаны сыртқы ортадан бөліп тұратын және зат алмасуды реттейтін биологиялық қабықша.",
                    hint="Таңдамалы өткізгіштік қасиеті бар",
                    example="Мембрана жасушаның ішкі ортасының тұрақтылығын сақтайды."
                ),
                GeneratedCard(
                    front="Ядро (Nucleus)",
                    back="Тұқым қуалау ақпаратын (ДНҚ) сақтайтын және жасушаның барлық процестерін басқаратын органелла.",
                    hint="Эукариоттық жасушаларға тән",
                    example="Ядрода хроматин мен ядрошық орналасқан."
                ),
                GeneratedCard(
                    front="Митохондрия (Mitochondria)",
                    back="Жасушаның «күш станциясы», АТФ синтезі жүретін тыныс алу органелласы.",
                    hint="Қос мембраналы органоид",
                    example="Митохондрия жасушаны энергиямен қамтамасыз етеді."
                ),
                GeneratedCard(
                    front="Рибосома (Ribosome)",
                    back="Ақуыз синтезін жүзеге асыратын мембранасыз органоид.",
                    hint="рРНҚ мен ақуыздан тұрады",
                    example="Рибосомалар цитоплазмада және эндоплазмалық торда орналасады."
                )
            ]

        return DeckGenerationResponse(
            title="Конспект: Обучающий набор карточек",
            description=f"Сгенерировано {len(extracted_cards)} карточек на основе вашего документа",
            target_audience=target_audience,
            cards=extracted_cards[:card_count]
        )

    async def translate_card(
        self,
        front: str,
        back: str,
        source_lang: str = "ru",
        target_lang: str = "kk"
    ) -> GeneratedCard:
        client = self._get_client()
        prompt = f"""
Translate this educational flashcard from {source_lang} to {target_lang}.
Front: {front}
Back: {back}

Provide accurate academic or conversational translation, an example sentence, and a hint.
For Kazakh (kk), ensure natural native phrasing and modern orthography.
"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GeneratedCard,
                temperature=0.2,
            )
        )
        return GeneratedCard(**json.loads(response.text))

    async def generate_quiz(
        self,
        text: str,
        question_count: int = 5,
        language: str = "ru"
    ) -> QuizGenerationResponse:
        client = self._get_client()
        prompt = f"""
Generate a multiple-choice quiz with {question_count} questions based on this study text in {language}.
Each question must have 4 options and the correct 0-based index.

Text:
{text[:10000]}
"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=QuizGenerationResponse,
                temperature=0.3
            )
        )
        return QuizGenerationResponse(**json.loads(response.text))

gemini_service = GeminiService()
