from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.security import get_password_hash
from app.models.card import Card
from app.models.deck import Audience, Deck, SourceType
from app.models.user import User, UserRole


PUBLIC_LIBRARY_DATA = [
    {
        "title": "ҰБТ / ЕНТ — Қазақстан тарихы",
        "description": "Негізгі даталар, хандар, шайқастар және маңызды оқиғалар.",
        "language": "kk",
        "audience": Audience.student,
        "source_type": SourceType.manual,
        "difficulty": 3,
        "cards": [
            {"front": "1465 жыл", "back": "Қазақ хандығының құрылған жылы (Керей мен Жәнібек хандар).", "hint": "Шу мен Талас өңірі, Қозыбасы", "example": "Мұхаммед Хайдар Дулатидің «Тарих-и Рашиди» еңбегінде жазылған."},
            {"front": "Қасым хан (1511–1521)", "back": "Қазақ хандығының жер аумағын кеңейтіп, халық санын 1 миллионға жеткізген хан.", "hint": "«Қасым ханның қасқа жолы» заңдар жинағы", "example": "Қасым хан тұсында хандық Еділден Жетісуға дейін жетті."},
            {"front": "Тәуке хан (1680–1715)", "back": "«Жеті жарғы» заңдар жинағын қабылдаған Қазақ хандығының билеушісі.", "hint": "Төле би, Қазыбек би, Әйтеке би", "example": "Күлтөбенің басында күнде кеңес өткізген."},
            {"front": "Аңырақай шайқасы (1729/1730)", "back": "Қазақ жасақтарының жоңғар басқыншыларына қарсы ірі жеңісті шайқасы.", "hint": "Бөгенбай, Қабанбай, Наурызбай батырлар", "example": "Балқаш көлінің оңтүстігінде өтті."},
            {"front": "1991 жыл, 16 желтоқсан", "back": "Қазақстан Республикасының Мемлекеттік Тәуелсіздігі жарияланған күн.", "hint": "Тәуелсіздік күні", "example": "«ҚР мемлекеттік тәуелсіздігі туралы» Конституциялық заң қабылданды."},
            {"front": "1993 жыл, 15 қараша", "back": "Қазақстанның ұлттық валютасы — Теңге айналымға енгізілді.", "hint": "Ұлттық валюта күні", "example": "Алғашқы теңге купюраларында әл-Фараби, Абай бейнеленді."},
        ],
    },
    {
        "title": "IELTS Band 7.5+ Idioms & Collocations",
        "description": "Essential idioms and academic collocations for IELTS Speaking & Writing.",
        "language": "en",
        "audience": Audience.student,
        "source_type": SourceType.ai,
        "difficulty": 3,
        "cards": [
            {"front": "Hit the nail on the head", "back": "Попасть в самую точку / Describe exactly what is causing a situation.", "hint": "Idiom for accuracy", "example": "Your analysis really hit the nail on the head."},
            {"front": "A double-edged sword", "back": "Палка о двух концах / Something with both advantages and disadvantages.", "hint": "Useful in IELTS Writing Task 2", "example": "Social media is a double-edged sword for teenagers."},
            {"front": "Bridge the gap", "back": "Сократить разрыв / Reduce the difference between two groups.", "hint": "Academic collocation", "example": "Education helps bridge the gap between rich and poor."},
            {"front": "Food for thought", "back": "Пища для размышлений / Something worth thinking seriously about.", "hint": "Speaking Part 3 phrase", "example": "The lecture gave us plenty of food for thought."},
            {"front": "Take into account", "back": "Принимать во внимание / Consider something when making a decision.", "hint": "Formal collocation", "example": "Governments must take environmental costs into account."},
            {"front": "Curb emissions", "back": "Сдерживать выбросы / Control or limit pollution output.", "hint": "Environment topic collocation", "example": "Strict laws are needed to curb carbon emissions."},
        ],
    },
    {
        "title": "Биология: Анатомия человека",
        "description": "Строение органов, кровеносная и нервная система для студентов.",
        "language": "ru",
        "audience": Audience.student,
        "source_type": SourceType.manual,
        "difficulty": 2,
        "cards": [
            {"front": "Аорта", "back": "Самая крупная артерия большого круга кровообращения, выходящая из левого желудочка сердца.", "hint": "Несёт артериальную кровь ко всем органам", "example": "От дуги аорты отходят сонные и подключичные артерии."},
            {"front": "Нейрон", "back": "Основная структурно-функциональная клетка нервной системы, передающая нервные импульсы.", "hint": "Состоит из тела, дендритов и аксона", "example": "Сигнал передаётся от аксона одного нейрона к дендриту другого через синапс."},
            {"front": "Альвеолы", "back": "Пузырьковидные образования в лёгких, где происходит газообмен между воздухом и кровью.", "hint": "Оплетены густой сетью капилляров", "example": "В лёгких человека около 300 миллионов альвеол."},
            {"front": "Нефрон", "back": "Структурно-функциональная единица почки, осуществляющая фильтрацию крови и образование мочи.", "hint": "Включает капсулу Шумлянского–Боумена и канальцы", "example": "В каждой почке насчитывается около 1 миллиона нефронов."},
            {"front": "Гемоглобин", "back": "Железосодержащий белок эритроцитов, переносящий кислород от лёгких к тканям.", "hint": "Содержит ион Fe²⁺ в составе гема", "example": "Снижение уровня гемоглобина называется анемией."},
            {"front": "Диафрагма", "back": "Главная дыхательная мышца, разделяющая грудную и брюшную полости.", "hint": "При сокращении опускается, обеспечивая вдох", "example": "Диафрагмальное дыхание способствует глубокой вентиляции лёгких."},
        ],
    },
]


async def _create_deck_with_cards(db: AsyncSession, user_id, deck_def: dict, is_public: bool = False) -> Deck:
    cards_data = deck_def["cards"]
    deck = Deck(
        user_id=user_id,
        title=deck_def["title"],
        description=deck_def["description"],
        source_type=deck_def["source_type"],
        language=deck_def["language"],
        difficulty=deck_def["difficulty"],
        audience=deck_def["audience"],
        is_public=is_public,
        card_count=len(cards_data),
    )
    db.add(deck)
    await db.flush()

    for idx, c in enumerate(cards_data):
        card = Card(
            deck_id=deck.id,
            front=c["front"],
            back=c["back"],
            hint=c.get("hint"),
            extra_fields={"example": c["example"]} if c.get("example") else None,
            position=idx,
        )
        db.add(card)
    return deck


async def ensure_public_library(db: AsyncSession) -> None:
    """Seed public community decks once if no public decks exist."""
    count_res = await db.execute(select(func.count(Deck.id)).where(Deck.is_public == True))
    if (count_res.scalar() or 0) > 0:
        return

    community_email = "community@bilimcards.local"
    res = await db.execute(select(User).where(User.email == community_email))
    community_user = res.scalars().first()
    if not community_user:
        community_user = User(
            email=community_email,
            username="bilim_community",
            password_hash=get_password_hash("community-system-account-locked"),
            role=UserRole.teacher,
            preferred_language="kk",
            xp=1200,
            level=12,
            settings={"starter_seeded": True},
        )
        db.add(community_user)
        await db.flush()

    for deck_def in PUBLIC_LIBRARY_DATA:
        await _create_deck_with_cards(db, community_user.id, deck_def, is_public=True)

    await db.commit()
