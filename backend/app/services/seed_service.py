from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.security import get_password_hash
from app.models.card import Card
from app.models.deck import Audience, Deck, SourceType
from app.models.user import User, UserRole


STARTER_DECKS_DATA = [
    {
        "title": "Қазақ тілі: Негізгі сөздер (A1)",
        "description": "Базалық лексика: сәлемдесу, отбасы, сандар және күнделікті сөздер.",
        "language": "kk",
        "audience": Audience.kids,
        "source_type": SourceType.manual,
        "difficulty": 1,
        "cards": [
            {"front": "Сәлем (Sälem)", "back": "Привет / Hello", "hint": "Негізгі сәлемдесу", "example": "Сәлем, достым! Қалың қалай?"},
            {"front": "Рахмет (Rahmet)", "back": "Спасибо / Thank you", "hint": "Алғыс айту сөзі", "example": "Көмегің үшін үлкен рахмет!"},
            {"front": "Кешіріңіз (Keşırıñız)", "back": "Извините / Excuse me", "hint": "Сыпайы өтініш немесе кешірім", "example": "Кешіріңіз, кітапхана қайда?"},
            {"front": "Ана / Әке (Ana / Äke)", "back": "Мама / Папа — Mother / Father", "hint": "Отбасы мүшелері", "example": "Менің анам мен әкем өте мейірімді."},
            {"front": "Дос (Dos)", "back": "Друг / Friend", "hint": "Жақын серік", "example": "Шын дос қиындықта танылады."},
            {"front": "Мектеп (Mektep)", "back": "Школа / School", "hint": "Білім ордасы", "example": "Мен таңертең мектепке барамын."},
            {"front": "Кітап (Kıtap)", "back": "Книга / Book", "hint": "Білім бұлағы", "example": "Бұл қызықты кітап екен."},
            {"front": "Су (Su)", "back": "Вода / Water", "hint": "Тіршілік көзі", "example": "Маған бір стақан таза су беріңізші."},
            {"front": "Нан (Nan)", "back": "Хлеб / Bread", "hint": "Дастархан берекесі", "example": "Ыстық нан өте дәмді."},
            {"front": "Үй (Üi)", "back": "Дом / Home", "hint": "Отбасы мекені", "example": "Біздің үй кең әрі жарық."},
            {"front": "Күн / Ай (Kün / Ai)", "back": "Солнце / Луна — Sun / Moon", "hint": "Табиғат құбылыстары", "example": "Күндіз күн жарқырайды, түнде ай туады."},
            {"front": "Сау болыңыз (Sau bolyñyz)", "back": "До свидания / Goodbye", "hint": "Қоштасу сөзі", "example": "Ертең кездескенше, сау болыңыз!"},
        ],
    },
    {
        "title": "English Vocabulary (IELTS Academic)",
        "description": "High-frequency academic terms with definitions, collocations, and usage examples.",
        "language": "en",
        "audience": Audience.student,
        "source_type": SourceType.ai,
        "difficulty": 3,
        "cards": [
            {"front": "Ubiquitous", "back": "Вездесущий, встречающийся повсюду / Present everywhere", "hint": "Collocation: ubiquitous presence / technology", "example": "Smartphones have become ubiquitous in modern classrooms."},
            {"front": "Mitigate", "back": "Смягчать, уменьшать (риск/ущерб) / Make less severe", "hint": "Collocation: mitigate the effects / risks", "example": "Planting trees helps mitigate the impact of climate change."},
            {"front": "Resilient", "back": "Устойчивый, быстро восстанавливающийся / Able to recover quickly", "hint": "Noun: resilience", "example": "A resilient ecosystem can recover after environmental shocks."},
            {"front": "Ambiguous", "back": "Двусмысленный, неоднозначный / Open to more than one interpretation", "hint": "Antonym: explicit, clear", "example": "The survey question was ambiguous and confused respondents."},
            {"front": "Corroborate", "back": "Подтверждать фактами / Confirm or give support to a statement", "hint": "Synonym: substantiate, verify", "example": "New fossils corroborate the scientist's evolutionary theory."},
            {"front": "Disparity", "back": "Неравенство, существенное различие / A great difference", "hint": "Collocation: economic disparity", "example": "There is a growing disparity between urban and rural incomes."},
            {"front": "Pragmatic", "back": "Прагматичный, практичный / Dealing with things sensibly and realistically", "hint": "Focused on practical results", "example": "The university adopted a pragmatic approach to remote learning."},
            {"front": "Exacerbate", "back": "Усугублять, обострять / Make a problem or bad situation worse", "hint": "Antonym: alleviate", "example": "Heavy traffic only exacerbates air pollution in large cities."},
            {"front": "Inevitable", "back": "Неизбежный / Certain to happen; unavoidable", "hint": "Noun: inevitability", "example": "Digital transformation is an inevitable part of modern education."},
            {"front": "Substantial", "back": "Значительный, существенный / Of considerable importance or size", "hint": "Collocation: substantial improvement", "example": "Students made substantial progress after four weeks of practice."},
            {"front": "Proliferate", "back": "Быстро расти, распространяться / Increase rapidly in numbers", "hint": "Noun: proliferation", "example": "Online learning platforms have proliferated over the past decade."},
            {"front": "Scrutinize", "back": "Тщательно изучать, проверять / Examine or inspect closely", "hint": "Noun: scrutiny", "example": "Researchers carefully scrutinized the laboratory results."},
        ],
    },
    {
        "title": "Конспект: Биология және Генетика",
        "description": "ДНҚ, РНҚ, жасуша құрылысы, органоидтар және Мендель заңдары.",
        "language": "kk",
        "audience": Audience.student,
        "source_type": SourceType.pdf,
        "difficulty": 2,
        "cards": [
            {"front": "Жасуша (Клетка)", "back": "Барлық тірі ағзалардың құрылымдық және функционалдық ең кіші бірлігі.", "hint": "Жасуша теориясы (Шванн, Шлейден)", "example": "Өсімдік және жасуша құрылысында айырмашылықтар бар."},
            {"front": "Ядро (Nucleus)", "back": "Тұқым қуалау ақпаратын (ДНҚ) сақтайтын және жасуша тіршілігін басқаратын органелла.", "hint": "Тек эукариоттарда болады", "example": "Ядро қабықшасы екі мембранадан тұрады."},
            {"front": "Митохондрия", "back": "Жасушаны энергиямен (АТФ) қамтамасыз ететін тыныс алу органоиды.", "hint": "«Жасушаның энергетикалық станциясы»", "example": "Бұлшықет жасушаларында митохондрия саны өте көп."},
            {"front": "Рибосома", "back": "Ақпараттық РНҚ негізінде ақуыз (белок) синтезін жүзеге асыратын органоид.", "hint": "Мембранасыз органоид", "example": "Рибосомалар цитоплазмада және ЭПТ бетінде орналасады."},
            {"front": "ДНҚ (Дезоксирибонуклеин қышқылы)", "back": "Тұқым қуалау ақпаратын сақтайтын қос шиыршықты полимер.", "hint": "Аденин-Тимин, Гуанин-Цитозин комплементарлығы", "example": "ДНҚ молекуласы 1953 жылы Уотсон мен Крик арқылы ашылды."},
            {"front": "РНҚ (Рибонуклеин қышқылы)", "back": "ДНҚ-дан ақпаратты тасымалдап, ақуыз синтезіне қатысатын бір тізбекті молекула.", "hint": "Тимин орнына Урацил (U) болады", "example": "РНҚ-ның үш негізгі түрі бар: аРНҚ, тРНҚ, рРНҚ."},
            {"front": "Хлоропласт", "back": "Өсімдік жасушаларында фотосинтез процесі жүретін жасыл пластид.", "hint": "Құрамында хлорофилл пигменті бар", "example": "Хлоропласта күн сәулесінің энергиясы химиялық энергияға айналады."},
            {"front": "Митоз", "back": "Сомалық жасушалардың бөлінуі, нәтижесінде хромосома жиынтығы өзгермейтін 2 жас жасуша түзіледі.", "hint": "Фазалары: Профаза, Метафаза, Анафаза, Телофаза", "example": "Ағзаның өсуі мен тіндердің жаңаруы митоз арқылы жүреді."},
            {"front": "Мейоз", "back": "Жыныс жасушаларының (гаметалардың) түзілуіне әкелетін редукциялық бөліну.", "hint": "Хромосома саны екі есе азаяды (2n -> n)", "example": "Мейоз кезінде кроссинговер процесі жүреді."},
            {"front": "Мендельдің 1-заңы (Біркелкілік заңы)", "back": "Гомозиготалы ата-ана дараларын будандастырғанда бірінші ұрпақ (F1) гибридтері біркелкі болады.", "hint": "Доминантты белгі толық көрінеді", "example": "Сары және жасыл бұршақты будандастырғанда F1 толығымен сары болады."},
            {"front": "Генотип және Фенотип", "back": "Генотип — ағзаның барлық гендер жиынтығы; Фенотип — сыртқы және ішкі белгілер жиынтығы.", "hint": "Фенотип = Генотип + Орта", "example": "Көздің түсі — фенотиптік белгі."},
            {"front": "Мутация", "back": "ДНҚ тізбегіндегі тұқым қуалайтын кенеттен болатын өзгерістер.", "hint": "Гендік, хромосомалық және геномдық болып бөлінеді", "example": "Мутация эволюциялық процестің негізгі материалы болып табылады."},
        ],
    },
]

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


async def ensure_user_starter_decks(db: AsyncSession, user: User) -> None:
    """Seed starter decks once per user if they don't have any decks yet."""
    settings_dict = dict(user.settings or {})
    if settings_dict.get("starter_seeded"):
        return

    count_res = await db.execute(select(func.count(Deck.id)).where(Deck.user_id == user.id))
    existing_count = count_res.scalar() or 0
    if existing_count == 0:
        for deck_def in STARTER_DECKS_DATA:
            await _create_deck_with_cards(db, user.id, deck_def, is_public=False)

    settings_dict["starter_seeded"] = True
    user.settings = settings_dict
    await db.commit()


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
