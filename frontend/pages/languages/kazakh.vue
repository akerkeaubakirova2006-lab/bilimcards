<script setup lang="ts">
const { createDeck } = useDeck()

const activeTab = ref<'words' | 'phrases' | 'proverbs'>('words')
const selectedCategory = ref('all')
const searchQuery = ref('')
const isLatinMode = ref(false)
const savingDeck = ref(false)
const savedDeckId = ref<string | null>(null)

const categories = [
  { id: 'all', label: 'Барлығы (Все)', icon: '✨' },
  { id: 'greetings', label: 'Сәлемдесу (Приветствия)', icon: '👋' },
  { id: 'family', label: 'Отбасы (Семья)', icon: '👨‍👩‍👧‍👦' },
  { id: 'education', label: 'Білім (Учёба)', icon: '📚' },
  { id: 'nature', label: 'Табиғат пен Отан', icon: '🏔️' },
  { id: 'food', label: 'Тағамдар (Еда)', icon: '🍽️' },
  { id: 'numbers', label: 'Сандар мен түстер', icon: '🎨' }
]

const kazakhVocabulary = [
  // Greetings
  { category: 'greetings', cyrillic: 'Қайырлы кеш', latin: 'Qaiyrly keş', ru: 'Добрый вечер', en: 'Good evening', example: 'Қайырлы кеш, құрметті қонақтар!', exampleLatin: 'Qaiyrly keş, qūrmettı qonaqtar!' },
  { category: 'greetings', cyrillic: 'Сәлем', latin: 'Sälem', ru: 'Привет', en: 'Hello', example: 'Сәлем, достым! Қалың қалай?', exampleLatin: 'Sälem, dostym! Qalyñ qalai?' },
  { category: 'greetings', cyrillic: 'Сәлеметсіз бе', latin: 'Sälemetsız be', ru: 'Здравствуйте (уважит.)', en: 'Hello (formal)', example: 'Сәлеметсіз бе, ағай! Кіруге бола ма?', exampleLatin: 'Sälemetsız be, ağai! Kıruge bola ma?' },
  { category: 'greetings', cyrillic: 'Қайырлы таң', latin: 'Qaiyrly tañ', ru: 'Доброе утро', en: 'Good morning', example: 'Қайырлы таң, қымбатты достар!', exampleLatin: 'Qaiyrly tañ, qymbatty dostar!' },
  { category: 'greetings', cyrillic: 'Рахмет', latin: 'Rahmet', ru: 'Спасибо', en: 'Thank you', example: 'Көмегіңіз үшін көп рахмет!', exampleLatin: 'Kömegıñız üşın köp rahmet!' },
  { category: 'greetings', cyrillic: 'Кешіріңіз', latin: 'Keşırıñız', ru: 'Извините / Простите', en: 'Excuse me / Sorry', example: 'Кешіріңіз, уақыт неше болды?', exampleLatin: 'Keşırıñız, uaqyt neşe boldy?' },
  { category: 'greetings', cyrillic: 'Сау болыңыз', latin: 'Sau bolyñyz', ru: 'До свидания', en: 'Goodbye', example: 'Ертең кездескенше, сау болыңыз!', exampleLatin: 'Erteñ kezdeskenşe, sau bolyñyz!' },

  // Family
  { category: 'family', cyrillic: 'Қарындас', latin: 'Qaryndas', ru: 'Младшая сестра (для брата)', en: 'Younger sister (of a brother)', example: 'Менің қарындасым мектепте оқиды.', exampleLatin: 'Menıñ qaryndasym mektepte oqidy.' },
  { category: 'family', cyrillic: 'Отбасы', latin: 'Otbasy', ru: 'Семья', en: 'Family', example: 'Менің отбасым өте тату.', exampleLatin: 'Menıñ otbasym öte tatu.' },
  { category: 'family', cyrillic: 'Ана / Әке', latin: 'Ana / Äke', ru: 'Мама / Папа', en: 'Mother / Father', example: 'Анам маған ертегі оқып береді.', exampleLatin: 'Anam mağan ertegı oqyp beredı.' },
  { category: 'family', cyrillic: 'Ата / Әже', latin: 'Ata / Äje', ru: 'Дедушка / Бабушка', en: 'Grandfather / Grandmother', example: 'Атам мен әжем ауылда тұрады.', exampleLatin: 'Atam men äjem auylda tūrady.' },
  { category: 'family', cyrillic: 'Достық', latin: 'Dostyq', ru: 'Дружба', en: 'Friendship', example: 'Шын достық ешқашан үзілмейді.', exampleLatin: 'Şyn dostyq eşqaşan üzılmeidı.' },
  { category: 'family', cyrillic: 'Бауыр', latin: 'Bauyr', ru: 'Брат / Родной человек', en: 'Sibling / Brother', example: 'Ағам мен інім — менің тірегім.', exampleLatin: 'Ağam men ınım — menıñ tıregım.' },
  { category: 'family', cyrillic: 'Қонақ', latin: 'Qonaq', ru: 'Гость', en: 'Guest', example: 'Қазақ халқы қонақты ерекше сыйлайды.', exampleLatin: 'Qazaq halqy qonaqty erekşe syilaidy.' },

  // Education
  { category: 'education', cyrillic: 'Кітапхана', latin: 'Kıtaphana', ru: 'Библиотека', en: 'Library', example: 'Біз кітапханадан кітап алдық.', exampleLatin: 'Bız kıtaphanadan kıtap aldyq.' },
  { category: 'education', cyrillic: 'Сабақ', latin: 'Sabaq', ru: 'Урок', en: 'Lesson', example: 'Бүгін сабақ ерте басталды.', exampleLatin: 'Bügın sabaq erte bastaldy.' },
  { category: 'education', cyrillic: 'Мектеп', latin: 'Mektep', ru: 'Школа', en: 'School', example: 'Мен жаңа мектепке барамын.', exampleLatin: 'Men jaña mektepke baramyn.' },
  { category: 'education', cyrillic: 'Кітап', latin: 'Kıtap', ru: 'Книга', en: 'Book', example: 'Кітап — білім бұлағы.', exampleLatin: 'Kıtap — bılım būlağy.' },
  { category: 'education', cyrillic: 'Ұстаз', latin: 'Ūstaz', ru: 'Учитель / Наставник', en: 'Teacher / Mentor', example: 'Ұстаз — ұлағатты тұлға.', exampleLatin: 'Ūstaz — ūlağatty tūlğa.' },
  { category: 'education', cyrillic: 'Білім', latin: 'Bılım', ru: 'Знание / Образование', en: 'Knowledge / Education', example: 'Білімді мыңды жығады.', exampleLatin: 'Bılımdı myñdy jyğady.' },
  { category: 'education', cyrillic: 'Дәптер мен қалам', latin: 'Däpter men qalam', ru: 'Тетрадь и ручка', en: 'Notebook and pen', example: 'Мен дәптеріме жаңа сөздер жаздым.', exampleLatin: 'Men däpterıme jaña sözder jazdym.' },
  { category: 'education', cyrillic: 'Университет', latin: 'Universitet', ru: 'Университет', en: 'University', example: 'Синтаксис пен ғылымды университетте зерттейміз.', exampleLatin: 'Sintaksis pen ğylymdy universitette zertteimız.' },

  // Nature & Homeland
  { category: 'nature', cyrillic: 'Өзен', latin: 'Özen', ru: 'Река', en: 'River', example: 'Ауылдың жанында өзен бар.', exampleLatin: 'Auyldyñ janynda özen bar.' },
  { category: 'nature', cyrillic: 'Орман', latin: 'Orman', ru: 'Лес', en: 'Forest', example: 'Біз орманда серуендедік.', exampleLatin: 'Bız ormanda seruendedık.' },
  { category: 'nature', cyrillic: 'Отан', latin: 'Otan', ru: 'Родина', en: 'Homeland', example: 'Отан отбасынан басталады.', exampleLatin: 'Otan otbasynan bastalady.' },
  { category: 'nature', cyrillic: 'Тау', latin: 'Tau', ru: 'Гора', en: 'Mountain', example: 'Алатаудың шыңдары ақ қармен жабылған.', exampleLatin: 'Alataudyñ şyñdary aq qarmen jabylğan.' },
  { category: 'nature', cyrillic: 'Көл', latin: 'Köl', ru: 'Озеро', en: 'Lake', example: 'Бурабай көлі өте мөлдір әрі сұлу.', exampleLatin: 'Burabai kölı öte möldır ärı sūlu.' },
  { category: 'nature', cyrillic: 'Дала', latin: 'Dala', ru: 'Степь / Поле', en: 'Steppe / Field', example: 'Кең байтақ қазақ даласы көз тартады.', exampleLatin: 'Keñ baitaq qazaq dalasy köz tartady.' },
  { category: 'nature', cyrillic: 'Денсаулық', latin: 'Densaulyq', ru: 'Здоровье', en: 'Health', example: 'Бірінші байлық — денсаулық.', exampleLatin: 'Bırınşı bailyq — densaulyq.' },
  { category: 'nature', cyrillic: 'Ауа райы', latin: 'Aua raiy', ru: 'Погода', en: 'Weather', example: 'Бүгін ауа райы өте жылы әрі ашық.', exampleLatin: 'Bügın aua raiy öte jyly ärı aşyq.' },

  // Food
  { category: 'food', cyrillic: 'Сүт', latin: 'Süt', ru: 'Молоко', en: 'Milk', example: 'Мен таңертең сүт ішемін.', exampleLatin: 'Men tañerteñ süt ışemın.' },
  { category: 'food', cyrillic: 'Ірімшік', latin: 'Irımşık', ru: 'Сыр', en: 'Cheese', example: 'Дастарқанда ірімшік бар.', exampleLatin: 'Dastarqanda ırımşık bar.' },
  { category: 'food', cyrillic: 'Нан', latin: 'Nan', ru: 'Хлеб', en: 'Bread', example: 'Дастархан басында ыстық нан бар.', exampleLatin: 'Dastarhan basynda ystyq nan bar.' },
  { category: 'food', cyrillic: 'Шай', latin: 'Şai', ru: 'Чай', en: 'Tea', example: 'Қазақтар сүт қатқан шайды жақсы көреді.', exampleLatin: 'Qazaqtar süt qatqan şaidy jaqsy köredı.' },
  { category: 'food', cyrillic: 'Алма', latin: 'Alma', ru: 'Яблоко', en: 'Apple', example: 'Алматының апорт алмасы бүкіл әлемге әйгілі.', exampleLatin: 'Almatynyñ aport almasy bükıl älemge äigılı.' },
  { category: 'food', cyrillic: 'Қымыз', latin: 'Qymyz', ru: 'Кумыс', en: 'Kumis (mare milk)', example: 'Қымыз — денсаулыққа өте пайдалы сусын.', exampleLatin: 'Qymyz — densaulyqqa öte paidaly susyn.' },
  { category: 'food', cyrillic: 'Су', latin: 'Su', ru: 'Вода', en: 'Water', example: 'Таза су — өмір нәрі.', exampleLatin: 'Taza su — ömır närı.' },
  { category: 'food', cyrillic: 'Бауырсақ', latin: 'Bauyrsaq', ru: 'Баурсак', en: 'Baursak (fried dough)', example: 'Мерекеде дастарханға ыстық бауырсақ қойылады.', exampleLatin: 'Merekede dastarhanğa ystyq bauyrsaq qoiylady.' },

  // Numbers & Colors
  { category: 'numbers', cyrillic: 'Төрт', latin: 'Tört', ru: 'Четыре', en: 'Four', example: 'Үстелде төрт кітап жатыр.', exampleLatin: 'Üstelde tört kıtap jatyr.' },
  { category: 'numbers', cyrillic: 'Он', latin: 'On', ru: 'Десять', en: 'Ten', example: 'Мен он жаңа сөз үйрендім.', exampleLatin: 'Men on jaña söz üirendım.' },
  { category: 'numbers', cyrillic: 'Бір, Екі, Үш', latin: 'Bır, Ekı, Üş', ru: 'Один, Два, Три', en: 'One, Two, Three', example: 'Бір, екі, үш — біз ойнауға дайынбыз!', exampleLatin: 'Bır, ekı, üş — bız oinauğa daiynbyz!' },
  { category: 'numbers', cyrillic: 'Жеті', latin: 'Jetı', ru: 'Семь', en: 'Seven', example: 'Аптада жеті күн бар.', exampleLatin: 'Aptada jetı kün bar.' },
  { category: 'numbers', cyrillic: 'Қызыл', latin: 'Qyzyl', ru: 'Красный', en: 'Red', example: 'Қызыл қызғалдақ көктемде гүлдейді.', exampleLatin: 'Qyzyl qyzğaldaq köktemde güldeidı.' },
  { category: 'numbers', cyrillic: 'Көк', latin: 'Kök', ru: 'Синий / Голубой', en: 'Blue', example: 'Еліміздің туы көк түсті.', exampleLatin: 'Elımızdıñ tuy kök tüstı.' },
  { category: 'numbers', cyrillic: 'Жасыл', latin: 'Jasyl', ru: 'Зелёный', en: 'Green', example: 'Көктемде барлық ағаш жасыл түске боялады.', exampleLatin: 'Köktemde barlyq ağaş jasyl tüske boialady.' },
  { category: 'numbers', cyrillic: 'Ақ / Қара', latin: 'Aq / Qara', ru: 'Белый / Чёрный', en: 'White / Black', example: 'Ақ қар тау басында жатыр.', exampleLatin: 'Aq qar tau basynda jatyr.' }
]

const conversationalPhrases = [
  { cyrillic: 'Қалыңыз қалай?', latin: 'Qalyñyz qalai?', ru: 'Как ваши дела?', en: 'How are you?', replyCyr: 'Рахмет, жақсы! Өзіңіз ше?', replyLat: 'Rahmet, jaqsy! Özıñız şe?', replyRu: 'Спасибо, хорошо! А у вас?' },
  { cyrillic: 'Сіздің атыңыз кім?', latin: 'Sızdıñ atyñyz kım?', ru: 'Как вас зовут?', en: 'What is your name?', replyCyr: 'Менің атым — Айгерім.', replyLat: 'Menıñ atym — Aigerım.', replyRu: 'Меня зовут Айгерим.' },
  { cyrillic: 'Танысқаныма қуаныштымын!', latin: 'Tanysqanyma quanyştymyn!', ru: 'Приятно познакомиться!', en: 'Nice to meet you!', replyCyr: 'Мен де өте қуаныштымын!', replyLat: 'Men de öte quanyştymyn!', replyRu: 'Мне тоже очень приятно!' },
  { cyrillic: 'Бұл неше теңге тұрады?', latin: 'Būl neşe teñge tūrady?', ru: 'Сколько это стоит?', en: 'How much does this cost?', replyCyr: 'Екі мың теңге тұрады.', replyLat: 'Ekı myñ teñge tūrady.', replyRu: 'Стоит две тысячи тенге.' },
  { cyrillic: 'Мен қазақша үйреніп жүрмін.', latin: 'Men qazaqşa üirenıp jürmın.', ru: 'Я учу казахский язык.', en: 'I am learning Kazakh.', replyCyr: 'Керемет! Сізге сәттілік тілеймін!', replyLat: 'Keremet! Sızge sättılık tıleimın!', replyRu: 'Отлично! Желаю вам удачи!' },
  { cyrillic: 'Кітапхана қай жерде орналасқан?', latin: 'Kıtaphana qai jerde ornalasqan?', ru: 'Где находится библиотека?', en: 'Where is the library located?', replyCyr: 'Тіке жүріп, оңға бұрылыңыз.', replyLat: 'Tıke jürıp, oñğa būrylyñyz.', replyRu: 'Идите прямо и поверните направо.' },
  { cyrillic: 'Маған көмектесе аласыз ба?', latin: 'Mağan kömektese alasyz ba?', ru: 'Вы можете мне помочь?', en: 'Can you help me?', replyCyr: 'Әрине, қуана көмектесемін!', replyLat: 'Ärine, quana kömektesemın!', replyRu: 'Конечно, с радостью помогу!' },
  { cyrillic: 'Қайталап айтыңызшы, өтінемін.', latin: 'Qaitalap aityñyzşy, ötınemın.', ru: 'Повторите, пожалуйста.', en: 'Could you please repeat that?', replyCyr: 'Жарайды, ақырын айтайын.', replyLat: 'Jaraidy, aqyryn aitaiyn.', replyRu: 'Хорошо, скажу помедленнее.' },
  { cyrillic: 'Бүгін сабақ өте қызықты өтті.', latin: 'Bügın sabaq öte qyzyqty öttı.', ru: 'Сегодня урок прошёл очень интересно.', en: 'Today’s lesson was very interesting.', replyCyr: 'Иә, көп жаңа нәрсе білдік!', replyLat: 'Iä, köp jaña närse bıldık!', replyRu: 'Да, мы узнали много нового!' },
  { cyrillic: 'Ас болсын!', latin: 'As bolsyn!', ru: 'Приятного аппетита!', en: 'Enjoy your meal!', replyCyr: 'Рахмет, бірге болсын!', replyLat: 'Rahmet, bırge bolsyn!', replyRu: 'Спасибо, и вам!' }
]

const kazakhProverbs = [
  { cyrillic: 'Білекті бірді жығады, білімді мыңды жығады.', latin: 'Bılektı bırdı jyğady, bılımdı myñdy jyğady.', ru: 'Сильный победит одного, знающий — тысячу.', en: 'Knowledge is stronger than physical strength.' },
  { cyrillic: 'Отан оттан да ыстық.', latin: 'Otan ottan da ystyq.', ru: 'Родина горячее огня (нет ничего дороже Родины).', en: 'There is no place like home / Homeland is dearest.' },
  { cyrillic: 'Еңбек түбі — береке.', latin: 'Eñbek tübı — bereke.', ru: 'В основе труда — достаток и благополучие.', en: 'Hard work brings prosperity.' },
  { cyrillic: 'Жеті рет өлшеп, бір рет кес.', latin: 'Jetı ret ölşep, bır ret kes.', ru: 'Семь раз отмерь, один раз отрежь.', en: 'Measure seven times, cut once.' },
  { cyrillic: 'Көз — қорқақ, қол — батыр.', latin: 'Köz — qorqaq, qol — batyr.', ru: 'Глаза боятся, а руки делают.', en: 'The eyes are fearful, the hands are brave.' },
  { cyrillic: 'Ағаш тамырымен, адам досымен мықты.', latin: 'Ağaş tamyrymen, adam dosymen myqty.', ru: 'Дерево крепко корнями, а человек — друзьями.', en: 'A tree is strong by its roots, a person by their friends.' },
  { cyrillic: 'Оқу — білім бұлағы, білім — өмір шырағы.', latin: 'Oqu — bılım būlağy, bılım — ömır şyrağy.', ru: 'Учение — родник знаний, знание — светоч жизни.', en: 'Learning is the spring of knowledge; knowledge is the light of life.' },
  { cyrillic: 'Тіл тас жарады, тас жармаса бас жарады.', latin: 'Tıl tas jarady, tas jarmasa bas jarady.', ru: 'Слово может расколоть камень (сила слова велика).', en: 'Words are mightier than stone.' },
  { cyrillic: 'Сәлем — сөздің анасы.', latin: 'Sälem — sözdıñ anasy.', ru: 'Приветствие — мать всякой речи.', en: 'Greeting is the mother of speech.' },
  { cyrillic: 'Ынтымақ жүрген жерде ырыс бірге жүреді.', latin: 'Yntymaq jürgen jerde yrys bırge jüredı.', ru: 'Где царит согласие, там и благодать.', en: 'Where unity walks, prosperity follows.' }
]

const filteredVocab = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  return kazakhVocabulary.filter((item) => {
    const matchCat = selectedCategory.value === 'all' || item.category === selectedCategory.value
    const matchQuery = !q ||
      item.cyrillic.toLowerCase().includes(q) ||
      item.latin.toLowerCase().includes(q) ||
      item.ru.toLowerCase().includes(q) ||
      item.en.toLowerCase().includes(q)
    return matchCat && matchQuery
  })
})

const filteredPhrases = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  if (!q) return conversationalPhrases
  return conversationalPhrases.filter((p) =>
    p.cyrillic.toLowerCase().includes(q) ||
    p.latin.toLowerCase().includes(q) ||
    p.ru.toLowerCase().includes(q) ||
    p.en.toLowerCase().includes(q)
  )
})

const filteredProverbs = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  if (!q) return kazakhProverbs
  return kazakhProverbs.filter((p) =>
    p.cyrillic.toLowerCase().includes(q) ||
    p.latin.toLowerCase().includes(q) ||
    p.ru.toLowerCase().includes(q) ||
    p.en.toLowerCase().includes(q)
  )
})

const speakKazakh = (text: string) => {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel()
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'kk-KZ'
    utterance.rate = 0.92
    window.speechSynthesis.speak(utterance)
  }
}

const saveCurrentTabAsDeck = async () => {
  if (savingDeck.value) return
  savingDeck.value = true
  savedDeckId.value = null
  try {
    let title = 'Қазақ тілі: Сөздік'
    let cards: Array<{ front: string; back: string; hint?: string; extra_fields?: Record<string, any> }> = []

    if (activeTab.value === 'words') {
      const catLabel = categories.find((c) => c.id === selectedCategory.value)?.label || 'Словарь'
      title = `Қазақ тілі — ${catLabel}`
      cards = filteredVocab.value.map((w) => ({
        front: `${w.cyrillic} (${w.latin})`,
        back: `${w.ru} / ${w.en}`,
        hint: isLatinMode.value ? w.latin : w.cyrillic,
        extra_fields: { example: w.example }
      }))
    } else if (activeTab.value === 'phrases') {
      title = 'Қазақ тілі — Разговорные фразы'
      cards = filteredPhrases.value.map((p) => ({
        front: `${p.cyrillic} (${p.latin})`,
        back: `${p.ru} / ${p.en}`,
        hint: `Ответ: ${p.replyCyr}`,
        extra_fields: { example: p.replyRu }
      }))
    } else {
      title = 'Қазақ тілі — Мақал-мәтелдер (Пословицы)'
      cards = filteredProverbs.value.map((p) => ({
        front: p.cyrillic,
        back: p.ru,
        hint: p.latin,
        extra_fields: { example: p.en }
      }))
    }

    if (cards.length === 0) return

    const deck = await createDeck({
      title,
      description: `Сохранено из «Қазақ тілі орталығы» (${cards.length} карточек)`,
      language: 'kk',
      audience: 'student',
      source_type: 'manual',
      cards
    })
    savedDeckId.value = deck.id
  } catch (err: any) {
    alert('Ошибка сохранения колоды: ' + (err?.data?.detail || err?.message))
  } finally {
    savingDeck.value = false
  }
}
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-6">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-2">
          <span>🇰🇿</span>
          <span>Қазақ тілін үйрену орталығы</span>
        </h1>
        <p class="text-sm text-slate-500 mt-1">
          {{ kazakhVocabulary.length }} тематических слов, {{ conversationalPhrases.length }} диалоговых фраз и {{ kazakhProverbs.length }} мақал-мәтелдер с озвучкой и латиницей.
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <div class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm text-xs">
          <span :class="{ 'font-bold text-indigo-600 dark:text-indigo-400': !isLatinMode }">Кириллица</span>
          <UToggle v-model="isLatinMode" />
          <span :class="{ 'font-bold text-indigo-600 dark:text-indigo-400': isLatinMode }">Латын әліпбиі</span>
        </div>

        <UButton color="emerald" :loading="savingDeck" @click="saveCurrentTabAsDeck" class="font-bold">
          💾 Сохранить в колоды
        </UButton>
      </div>
    </div>

    <div v-if="savedDeckId" class="p-4 rounded-2xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 flex items-center justify-between">
      <span class="text-sm font-semibold text-emerald-800 dark:text-emerald-200">
        ✅ Набор сохранён в «Мои колоды»!
      </span>
      <UButton :to="`/study/${savedDeckId}`" size="sm" color="primary" class="font-bold">
        Учить сейчас 🚀
      </UButton>
    </div>

    <!-- NAVIGATION TABS & SEARCH -->
    <div class="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-white dark:bg-slate-900 p-3 rounded-2xl border border-slate-200 dark:border-slate-800">
      <div class="flex flex-wrap gap-2">
        <UButton
          :variant="activeTab === 'words' ? 'solid' : 'ghost'"
          :color="activeTab === 'words' ? 'primary' : 'gray'"
          @click="activeTab = 'words'"
          class="font-bold"
        >
          📖 Сөздік ({{ kazakhVocabulary.length }})
        </UButton>
        <UButton
          :variant="activeTab === 'phrases' ? 'solid' : 'ghost'"
          :color="activeTab === 'phrases' ? 'primary' : 'gray'"
          @click="activeTab = 'phrases'"
          class="font-bold"
        >
          💬 Сұхбат фразалары ({{ conversationalPhrases.length }})
        </UButton>
        <UButton
          :variant="activeTab === 'proverbs' ? 'solid' : 'ghost'"
          :color="activeTab === 'proverbs' ? 'primary' : 'gray'"
          @click="activeTab = 'proverbs'"
          class="font-bold"
        >
          ✨ Мақал-мәтелдер ({{ kazakhProverbs.length }})
        </UButton>
      </div>

      <UInput v-model="searchQuery" placeholder="Поиск слова или перевода..." class="sm:w-64" />
    </div>

    <!-- CATEGORY PILLS FOR VOCABULARY -->
    <div v-if="activeTab === 'words'" class="flex flex-wrap gap-2">
      <button
        v-for="cat in categories"
        :key="cat.id"
        @click="selectedCategory = cat.id"
        class="px-3.5 py-1.5 rounded-full text-xs font-bold border transition flex items-center gap-1.5"
        :class="selectedCategory === cat.id
          ? 'bg-indigo-600 text-white border-indigo-600 shadow-sm'
          : 'bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-800 hover:border-indigo-400'"
      >
        <span>{{ cat.icon }}</span>
        <span>{{ cat.label }}</span>
      </button>
    </div>

    <!-- TAB 1: VOCABULARY CARDS -->
    <div v-if="activeTab === 'words'" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
      <div
        v-for="(item, idx) in filteredVocab"
        :key="idx"
        class="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition flex flex-col justify-between space-y-3"
      >
        <div class="space-y-3">
          <div class="flex justify-between items-start gap-2">
            <div>
              <h3 class="text-xl font-black text-indigo-600 dark:text-indigo-400">
                {{ isLatinMode ? item.latin : item.cyrillic }}
              </h3>
              <p class="text-[11px] text-slate-400 font-medium">
                {{ isLatinMode ? item.cyrillic : item.latin }}
              </p>
            </div>
            <button
              @click="speakKazakh(item.cyrillic)"
              class="p-2 rounded-full bg-indigo-50 dark:bg-indigo-950/50 text-indigo-600 dark:text-indigo-400 hover:scale-110 transition"
              title="Озвучить слово"
            >
              🔊
            </button>
          </div>

          <div class="space-y-1 text-sm">
            <div class="text-slate-800 dark:text-slate-200 font-semibold">🇷🇺 {{ item.ru }}</div>
            <div class="text-slate-500 text-xs">🇬🇧 {{ item.en }}</div>
          </div>
        </div>

        <div class="pt-2 border-t border-slate-100 dark:border-slate-800 flex items-start justify-between gap-2 text-xs italic text-slate-500 dark:text-slate-400">
          <span>"{{ isLatinMode ? item.exampleLatin : item.example }}"</span>
          <button
            @click="speakKazakh(item.example)"
            class="text-indigo-500 hover:text-indigo-700 shrink-0"
            title="Озвучить пример"
          >
            🔈
          </button>
        </div>
      </div>
    </div>

    <!-- TAB 2: CONVERSATIONAL PHRASES -->
    <div v-if="activeTab === 'phrases'" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div
        v-for="(p, idx) in filteredPhrases"
        :key="idx"
        class="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3"
      >
        <div class="flex justify-between items-start gap-3">
          <div>
            <h3 class="text-lg font-black text-indigo-600 dark:text-indigo-400">
              {{ isLatinMode ? p.latin : p.cyrillic }}
            </h3>
            <p class="text-xs text-slate-400">
              {{ isLatinMode ? p.cyrillic : p.latin }}
            </p>
          </div>
          <button
            @click="speakKazakh(p.cyrillic)"
            class="p-2 rounded-full bg-indigo-50 dark:bg-indigo-950/50 text-indigo-600 hover:scale-110 transition shrink-0"
            title="Озвучить фразу"
          >
            🔊
          </button>
        </div>

        <div class="text-sm space-y-1">
          <div class="font-semibold text-slate-800 dark:text-slate-200">🇷🇺 {{ p.ru }}</div>
          <div class="text-xs text-slate-500">🇬🇧 {{ p.en }}</div>
        </div>

        <div class="p-3 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900/60 space-y-1">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-emerald-700 dark:text-emerald-300">
              💬 Жауап / Ответ: {{ isLatinMode ? p.replyLat : p.replyCyr }}
            </span>
            <button @click="speakKazakh(p.replyCyr)" class="text-xs text-emerald-600 hover:scale-110">🔊</button>
          </div>
          <div class="text-xs text-slate-500 dark:text-slate-400">{{ p.replyRu }}</div>
        </div>
      </div>
    </div>

    <!-- TAB 3: PROVERBS -->
    <div v-if="activeTab === 'proverbs'" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div
        v-for="(m, idx) in filteredProverbs"
        :key="idx"
        class="p-6 rounded-2xl bg-gradient-to-br from-white to-amber-50/40 dark:from-slate-900 dark:to-amber-950/20 border border-amber-200/80 dark:border-amber-900/50 shadow-sm space-y-3"
      >
        <div class="flex justify-between items-start gap-3">
          <div>
            <span class="text-[11px] font-bold uppercase tracking-wider text-amber-600 dark:text-amber-400">Мақал #{{ idx + 1 }}</span>
            <h3 class="text-lg font-black text-slate-900 dark:text-white mt-0.5">
              «{{ isLatinMode ? m.latin : m.cyrillic }}»
            </h3>
            <p class="text-xs text-slate-400 mt-1">
              {{ isLatinMode ? m.cyrillic : m.latin }}
            </p>
          </div>
          <button
            @click="speakKazakh(m.cyrillic)"
            class="p-2 rounded-full bg-amber-100 dark:bg-amber-950 text-amber-700 dark:text-amber-300 hover:scale-110 transition shrink-0"
            title="Озвучить пословицу"
          >
            🔊
          </button>
        </div>

        <div class="pt-2 border-t border-amber-100 dark:border-amber-900/40 space-y-1 text-sm">
          <div class="text-slate-700 dark:text-slate-200">🇷🇺 {{ m.ru }}</div>
          <div class="text-xs text-slate-500">🇬🇧 {{ m.en }}</div>
        </div>
      </div>
    </div>

    <!-- CALLOUT FOR KIDS -->
    <div class="p-6 rounded-3xl bg-gradient-to-r from-emerald-500 to-teal-600 text-white flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
      <div>
        <h3 class="text-xl font-bold">Хотите изучать язык в формате игр?</h3>
        <p class="text-emerald-100 text-xs mt-1">Перейдите в детский режим с барсом Ирбисом, викторинами и игрой Memory.</p>
      </div>
      <UButton to="/kids" size="lg" class="bg-white text-emerald-800 hover:bg-slate-100 font-bold">
        В детский режим 🐆
      </UButton>
    </div>
  </div>
</template>
