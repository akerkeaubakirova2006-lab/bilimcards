<script setup lang="ts">
import confetti from 'canvas-confetti'

const { awardKidsXP } = useStudy()

interface WordPair {
  kk: string
  ru: string
  emoji: string
}

interface CityQuest {
  id: string
  name: string
  emoji: string
  task: string
  requiredStars: number
  words: WordPair[]
}

const citiesData: CityQuest[] = [
  {
    id: 'almaty',
    name: 'Алматы',
    emoji: '🍎',
    task: 'Үй жануарлары (Домашние животные)',
    requiredStars: 0,
    words: [
      { kk: 'Мысық', ru: 'Кошка', emoji: '🐱' },
      { kk: 'Ит', ru: 'Собака', emoji: '🐶' },
      { kk: 'Жылқы', ru: 'Лошадь', emoji: '🐴' },
      { kk: 'Сиыр', ru: 'Корова', emoji: '🐮' },
      { kk: 'Қой', ru: 'Овца', emoji: '🐑' },
      { kk: 'Қоян', ru: 'Кролик', emoji: '🐰' }
    ]
  },
  {
    id: 'astana',
    name: 'Астана',
    emoji: '🏛️',
    task: 'Түстер мен пішіндер (Цвета и формы)',
    requiredStars: 0,
    words: [
      { kk: 'Қызыл', ru: 'Красный', emoji: '🔴' },
      { kk: 'Көк', ru: 'Синий', emoji: '🔵' },
      { kk: 'Жасыл', ru: 'Зелёный', emoji: '🟢' },
      { kk: 'Сары', ru: 'Жёлтый', emoji: '🟡' },
      { kk: 'Жұлдыз', ru: 'Звезда', emoji: '⭐' },
      { kk: 'Шеңбер', ru: 'Круг', emoji: '⚪' }
    ]
  },
  {
    id: 'shymkent',
    name: 'Шымкент',
    emoji: '☀️',
    task: 'Жемістер мен көкөністер (Фрукты и овощи)',
    requiredStars: 2,
    words: [
      { kk: 'Алма', ru: 'Яблоко', emoji: '🍎' },
      { kk: 'Алмұрт', ru: 'Груша', emoji: '🍐' },
      { kk: 'Жүзім', ru: 'Виноград', emoji: '🍇' },
      { kk: 'Қарбыз', ru: 'Арбуз', emoji: '🍉' },
      { kk: 'Сәбіз', ru: 'Морковь', emoji: '🥕' },
      { kk: 'Қияр', ru: 'Огурец', emoji: '🥒' }
    ]
  },
  {
    id: 'burabay',
    name: 'Бурабай',
    emoji: '🌲',
    task: 'Орман аңдары (Лесные звери)',
    requiredStars: 4,
    words: [
      { kk: 'Түлкі', ru: 'Лиса', emoji: '🦊' },
      { kk: 'Қасқыр', ru: 'Волк', emoji: '🐺' },
      { kk: 'Аю', ru: 'Медведь', emoji: '🐻' },
      { kk: 'Тиін', ru: 'Белка', emoji: '🐿️' },
      { kk: 'Бұғы', ru: 'Олень', emoji: '🦌' },
      { kk: 'Үкі', ru: 'Сова', emoji: '🦉' }
    ]
  }
]

const starsByCity = ref<Record<string, number>>({
  almaty: 0,
  astana: 0,
  shymkent: 0,
  burabay: 0
})

const totalXp = ref(0)
const irbisSpeech = ref('Сәлем, кішкентай дос! Менің атым — Ирбис 🐆 Қаланы таңдап, «Ойнау!» батырмасын бас!')

onMounted(() => {
  try {
    const saved = localStorage.getItem('bilimcards_kids_progress')
    if (saved) {
      const parsed = JSON.parse(saved)
      if (parsed.starsByCity) starsByCity.value = { ...starsByCity.value, ...parsed.starsByCity }
      if (typeof parsed.totalXp === 'number') totalXp.value = parsed.totalXp
    }
  } catch {}
})

const saveProgress = () => {
  try {
    localStorage.setItem('bilimcards_kids_progress', JSON.stringify({
      starsByCity: starsByCity.value,
      totalXp: totalXp.value
    }))
  } catch {}
}

const totalStars = computed(() => Object.values(starsByCity.value).reduce((a, b) => a + b, 0))

const cities = computed(() =>
  citiesData.map((c) => ({
    ...c,
    stars: starsByCity.value[c.id] || 0,
    unlocked: totalStars.value >= c.requiredStars
  }))
)

// Active Game State
const activeCity = ref<CityQuest | null>(null)
const gameArena = ref<HTMLElement | null>(null)
let transitionTimer: ReturnType<typeof setTimeout> | undefined
const clearTransition = () => clearTimeout(transitionTimer)
onBeforeUnmount(clearTransition)
const gameMode = ref<'quiz' | 'memory'>('quiz')
const gameFinished = ref(false)
const earnedStars = ref(0)

// Quiz State
interface QuizItem {
  target: WordPair
  options: WordPair[]
}
const quizQuestions = ref<QuizItem[]>([])
const quizIndex = ref(0)
const quizCorrect = ref(0)
const quizMistakes = ref(0)
const quizFeedback = ref<'correct' | 'wrong' | null>(null)
const selectedOptionKk = ref<string | null>(null)

// Memory State
interface MemoryCard {
  uid: number
  pairKey: string
  label: string
  emoji?: string
  flipped: boolean
  matched: boolean
}
const memoryCards = ref<MemoryCard[]>([])
const flippedIndices = ref<number[]>([])
const memoryMoves = ref(0)
const memoryMatched = ref(0)
const memoryLocked = ref(false)

const speakKazakh = (text: string) => {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel()
    const u = new SpeechSynthesisUtterance(text)
    u.lang = 'kk-KZ'
    u.rate = 0.9
    window.speechSynthesis.speak(u)
  }
}

const shuffle = <T>(arr: T[]): T[] => {
  const copy = [...arr]
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

const startCityGame = (city: CityQuest, mode: 'quiz' | 'memory' = 'quiz') => {
  clearTransition()
  activeCity.value = city
  nextTick(() => {
    gameArena.value?.scrollIntoView({ block: 'start' })
    gameArena.value?.focus({ preventScroll: true })
  })
  gameMode.value = mode
  gameFinished.value = false
  earnedStars.value = 0

  if (mode === 'quiz') {
    const targets = shuffle(city.words).slice(0, 5)
    quizQuestions.value = targets.map((target) => {
      const distractors = shuffle(city.words.filter((w) => w.kk !== target.kk)).slice(0, 3)
      return {
        target,
        options: shuffle([target, ...distractors])
      }
    })
    quizIndex.value = 0
    quizCorrect.value = 0
    quizMistakes.value = 0
    quizFeedback.value = null
    selectedOptionKk.value = null
    irbisSpeech.value = `${city.name} қаласына қош келдің! Дұрыс қазақша сөзді тап! 🎯`
  } else {
    const pairs = shuffle(city.words).slice(0, 6)
    const deck: MemoryCard[] = []
    let uid = 0
    for (const p of pairs) {
      deck.push({ uid: uid++, pairKey: p.kk, label: p.kk, emoji: p.emoji, flipped: false, matched: false })
      deck.push({ uid: uid++, pairKey: p.kk, label: p.ru, flipped: false, matched: false })
    }
    memoryCards.value = shuffle(deck)
    flippedIndices.value = []
    memoryMoves.value = 0
    memoryMatched.value = 0
    memoryLocked.value = false
    irbisSpeech.value = `${city.name}: Жұпты тап (Найди пару)! Карточкаларды ашып, аудармасын сәйкестендір! 🃏`
  }
}

const currentQuiz = computed(() => quizQuestions.value[quizIndex.value] || null)

const answerQuiz = (opt: WordPair) => {
  if (!currentQuiz.value || quizFeedback.value === 'correct') return
  if (selectedOptionKk.value === opt.kk) return
  selectedOptionKk.value = opt.kk

  if (opt.kk === currentQuiz.value.target.kk) {
    quizFeedback.value = 'correct'
    quizCorrect.value++
    irbisSpeech.value = `Жарайсың! Молодец! «${opt.kk}» — это «${opt.ru}»! 🌟`
    speakKazakh(opt.kk)

    transitionTimer = setTimeout(() => {
      if (quizIndex.value < quizQuestions.value.length - 1) {
        quizIndex.value++
        quizFeedback.value = null
        selectedOptionKk.value = null
      } else {
        finishGame(Math.max(1, 3 - quizMistakes.value))
      }
    }, 900)
  } else {
    quizMistakes.value++
    quizFeedback.value = 'wrong'
    irbisSpeech.value = `Бұл «${opt.ru}» (${opt.kk}). Тағы байқап көр — Попробуй другой вариант! 💡`
  }
}

const flipMemoryCard = (idx: number) => {
  if (memoryLocked.value || gameFinished.value) return
  const card = memoryCards.value[idx]
  if (!card || card.flipped || card.matched) return

  card.flipped = true
  flippedIndices.value.push(idx)

  if (flippedIndices.value.length === 2) {
    memoryMoves.value++
    const [i1, i2] = flippedIndices.value
    const c1 = memoryCards.value[i1]
    const c2 = memoryCards.value[i2]

    if (c1.pairKey === c2.pairKey) {
      c1.matched = true
      c2.matched = true
      memoryMatched.value++
      flippedIndices.value = []
      speakKazakh(c1.pairKey)
      irbisSpeech.value = `Тамаша! Найдена пара: ${c1.pairKey}! 🎉`

      if (memoryMatched.value === memoryCards.value.length / 2) {
        const stars = memoryMoves.value <= 9 ? 3 : 2
        finishGame(stars)
      }
    } else {
      memoryLocked.value = true
      transitionTimer = setTimeout(() => {
        c1.flipped = false
        c2.flipped = false
        flippedIndices.value = []
        memoryLocked.value = false
      }, 750)
    }
  }
}

const finishGame = (stars: number) => {
  if (!activeCity.value || gameFinished.value) return
  gameFinished.value = true
  earnedStars.value = stars

  const prev = starsByCity.value[activeCity.value.id] || 0
  starsByCity.value[activeCity.value.id] = Math.max(prev, stars)
  const xpGained = stars * 15
  totalXp.value += xpGained
  saveProgress()
  void awardKidsXP(xpGained, activeCity.value.name)

  irbisSpeech.value = `Құттықтаймын! Поздравляю! Ты прошёл квест «${activeCity.value.name}» и получил ${'⭐'.repeat(stars)} (+${xpGained} XP)! 🏆`
  try {
    confetti({ particleCount: 110, spread: 80, origin: { y: 0.6 } })
  } catch {}
}

const closeGame = () => {
  clearTransition()
  activeCity.value = null
  irbisSpeech.value = 'Сәлем, кішкентай дос! Қай қалада ойнаймыз? Выбери город на карте! 🐆'
}
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <KidsMascot :speech="irbisSpeech" />

    <!-- KIDS SCORE SUMMARY BAR -->
    <div class="grid grid-cols-3 gap-4">
      <div class="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-amber-200 dark:border-amber-900/50 text-center shadow-sm">
        <div class="text-2xl font-black text-amber-500">⭐ {{ totalStars }} / 12</div>
        <div class="text-xs text-slate-500 font-semibold">Жұлдыздар (Звёзды)</div>
      </div>
      <div class="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-indigo-200 dark:border-indigo-900/50 text-center shadow-sm">
        <div class="text-2xl font-black text-indigo-600 dark:text-indigo-400">⚡ {{ totalXp }} XP</div>
        <div class="text-xs text-slate-500 font-semibold">Ұпай (Очки опыта)</div>
      </div>
      <div class="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-emerald-200 dark:border-emerald-900/50 text-center shadow-sm">
        <div class="text-2xl font-black text-emerald-600 dark:text-emerald-400">
          🗺️ {{ cities.filter(c => c.unlocked).length }} / {{ cities.length }}
        </div>
        <div class="text-xs text-slate-500 font-semibold">Ашық қалалар (Города)</div>
      </div>
    </div>

    <!-- ACTIVE MINI-GAME ARENA -->
    <div v-if="activeCity" ref="gameArena" tabindex="-1" class="bg-white dark:bg-slate-900 rounded-3xl border-2 border-amber-300 dark:border-amber-700 p-6 sm:p-8 shadow-xl space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 dark:border-slate-800 pb-4">
        <div class="flex items-center gap-3">
          <span class="text-4xl">{{ activeCity.emoji }}</span>
          <div>
            <h2 class="text-2xl font-black text-slate-900 dark:text-white">{{ activeCity.name }} — {{ activeCity.task }}</h2>
            <p class="text-xs text-slate-500">Выберите режим мини-игры и собирайте звёзды!</p>
          </div>
        </div>

        <div class="flex flex-wrap gap-2">
          <UButton
            size="sm"
            :color="gameMode === 'quiz' ? 'amber' : 'gray'"
            :variant="gameMode === 'quiz' ? 'solid' : 'soft'"
            class="font-bold"
            @click="startCityGame(activeCity, 'quiz')"
          >
            🎯 {{ $t('kids.game_speed') }}
          </UButton>
          <UButton
            size="sm"
            :color="gameMode === 'memory' ? 'amber' : 'gray'"
            :variant="gameMode === 'memory' ? 'solid' : 'soft'"
            class="font-bold"
            @click="startCityGame(activeCity, 'memory')"
          >
            🃏 {{ $t('kids.game_memory') }}
          </UButton>
          <UButton size="sm" color="gray" variant="ghost" @click="closeGame">✕ Картаға</UButton>
        </div>
      </div>

      <!-- FINISHED BANNER -->
      <div v-if="gameFinished" class="text-center py-8 space-y-4">
        <div class="text-6xl animate-bounce">🏆</div>
        <h3 class="text-2xl font-black text-slate-900 dark:text-white">
          Жарайсың! Квест «{{ activeCity.name }}» пройден!
        </h3>
        <div class="text-4xl">{{ '⭐'.repeat(earnedStars) }}</div>
        <p class="text-sm text-slate-500">
          Вы получили <strong>+{{ earnedStars * 15 }} XP</strong>! Проверьте карту — возможно, открылся новый город!
        </p>
        <div class="flex justify-center gap-3 pt-2">
          <UButton color="amber" size="lg" class="font-bold" @click="startCityGame(activeCity, gameMode)">
            🔄 Сыграть ещё раз
          </UButton>
          <UButton color="primary" size="lg" variant="soft" class="font-bold" @click="closeGame">
            🗺️ Вернуться к карте
          </UButton>
        </div>
      </div>

      <!-- MODE 1: QUIZ GAME -->
      <div v-else-if="gameMode === 'quiz' && currentQuiz" class="space-y-6">
        <div class="flex items-center justify-between text-xs font-bold text-slate-400">
          <span>Сұрақ / Вопрос {{ quizIndex + 1 }} / {{ quizQuestions.length }}</span>
          <span>Дұрыс: {{ quizCorrect }}</span>
        </div>

        <div class="w-full bg-amber-100 dark:bg-slate-800 h-2.5 rounded-full overflow-hidden">
          <div
            class="bg-amber-500 h-full transition-all duration-300"
            :style="{ width: `${((quizIndex + 1) / quizQuestions.length) * 100}%` }"
          ></div>
        </div>

        <div class="text-center p-6 rounded-2xl bg-gradient-to-br from-amber-50 to-orange-50 dark:from-slate-800 dark:to-amber-950/30 space-y-3">
          <div class="text-7xl">{{ currentQuiz.target.emoji }}</div>
          <p class="text-sm font-semibold text-slate-500">
            Бұл не? Как сказать по-казахски «<strong>{{ currentQuiz.target.ru }}</strong>»?
          </p>
          <button
            @click="speakKazakh(currentQuiz.target.kk)"
            class="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full bg-white dark:bg-slate-700 shadow-sm text-xs font-bold text-indigo-600 dark:text-indigo-300 hover:scale-105 transition"
          >
            🔊 Подсказка голосом
          </button>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <button
            v-for="opt in currentQuiz.options"
            :key="opt.kk"
            @click="answerQuiz(opt)"
            class="p-5 rounded-2xl border-2 text-left transition flex items-center justify-between font-bold text-lg shadow-sm hover:shadow-md"
            :class="[
              selectedOptionKk === opt.kk && quizFeedback === 'correct'
                ? 'bg-emerald-50 border-emerald-500 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-200'
                : selectedOptionKk === opt.kk && quizFeedback === 'wrong'
                  ? 'bg-red-50 border-red-400 text-red-700 dark:bg-red-950/50 dark:text-red-300'
                  : 'bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 hover:border-amber-400 text-slate-900 dark:text-white'
            ]"
          >
            <span>{{ opt.kk }}</span>
            <span class="text-2xl">{{ opt.emoji }}</span>
          </button>
        </div>
      </div>

      <!-- MODE 2: MEMORY GAME -->
      <div v-else-if="gameMode === 'memory'" class="space-y-4">
        <div class="flex items-center justify-between text-xs font-bold text-slate-500">
          <span>Табылған жұптар / Пары: {{ memoryMatched }} / {{ memoryCards.length / 2 }}</span>
          <span>Ходов: {{ memoryMoves }}</span>
        </div>

        <div class="grid grid-cols-3 sm:grid-cols-4 gap-3">
          <button
            v-for="(card, idx) in memoryCards"
            :key="card.uid"
            @click="flipMemoryCard(idx)"
            class="h-24 sm:h-28 rounded-2xl border-2 font-bold transition-all duration-200 flex flex-col items-center justify-center p-2 text-center shadow-sm"
            :class="[
              card.matched
                ? 'bg-emerald-50 dark:bg-emerald-950/50 border-emerald-400 text-emerald-700 dark:text-emerald-300 scale-95'
                : card.flipped
                  ? 'bg-amber-50 dark:bg-amber-950/50 border-amber-400 text-slate-900 dark:text-white'
                  : 'bg-gradient-to-br from-indigo-500 to-purple-600 border-indigo-400 text-white hover:scale-105 cursor-pointer'
            ]"
          >
            <template v-if="card.flipped || card.matched">
              <span v-if="card.emoji" class="text-2xl mb-1">{{ card.emoji }}</span>
              <span class="text-xs sm:text-sm leading-tight">{{ card.label }}</span>
            </template>
            <template v-else>
              <span class="text-2xl">🐆</span>
              <span class="text-[10px] opacity-80">Ашу</span>
            </template>
          </button>
        </div>
      </div>
    </div>

    <!-- JOURNEY MAP -->
    <div class="space-y-4">
      <h2 class="text-2xl font-black text-slate-900 dark:text-white flex items-center gap-2">
        <span>🏔️</span>
        <span>{{ $t('kids.journey_map') }}</span>
      </h2>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div
          v-for="city in cities"
          :key="city.id"
          class="p-6 rounded-3xl border-2 transition relative overflow-hidden"
          :class="city.unlocked
            ? 'bg-gradient-to-br from-amber-50 to-orange-50 dark:from-slate-900 dark:to-amber-950/40 border-amber-300 dark:border-amber-700 shadow-md'
            : 'bg-slate-100 dark:bg-slate-800 border-dashed border-slate-300 dark:border-slate-700 opacity-75'"
        >
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-3">
              <span class="text-4xl">{{ city.emoji }}</span>
              <div>
                <h3 class="font-black text-xl text-slate-900 dark:text-white">{{ city.name }}</h3>
                <p class="text-xs text-slate-500 font-medium">{{ city.task }}</p>
              </div>
            </div>

            <div v-if="city.unlocked" class="text-amber-500 text-lg">
              {{ city.stars > 0 ? '⭐'.repeat(city.stars) : '✨ Жаңа' }}
            </div>
            <div v-else class="text-slate-500 text-xs font-semibold text-right">
              🔒 {{ city.requiredStars }} ⭐ керек
            </div>
          </div>

          <div class="mt-4 pt-4 border-t border-amber-200 dark:border-amber-900 flex flex-wrap justify-between items-center gap-2" v-if="city.unlocked">
            <span class="text-xs text-slate-500">{{ city.words.length }} сөз</span>
            <div class="flex gap-2">
              <UButton
                size="sm"
                color="gray"
                variant="soft"
                class="font-bold rounded-xl"
                @click="startCityGame(city, 'memory')"
              >
                🃏 Memory
              </UButton>
              <UButton
                size="sm"
                color="amber"
                class="font-black rounded-xl shadow"
                @click="startCityGame(city, 'quiz')"
              >
                Ойнау! 🎮
              </UButton>
            </div>
          </div>
          <div v-else class="mt-4 pt-4 border-t border-slate-200 dark:border-slate-700 text-xs text-slate-500">
            Ашу үшін Алматы немесе Астана қалаларында {{ city.requiredStars }} жұлдыз жина!
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
