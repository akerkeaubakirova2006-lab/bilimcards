<script setup lang="ts">
import confetti from 'canvas-confetti'

const route = useRoute()
const { getDeck, getDeckCards } = useDeck()
const { getDueCards, submitReview } = useStudy()

const deckId = computed(() => route.params.id as string)
const isDailyDue = computed(() => deckId.value === 'due' || deckId.value === 'default')

const deckTitle = ref('Повторение карточек')
const cards = ref<any[]>([])
const loading = ref(true)
const errorMsg = ref('')

const currentIndex = ref(0)
const isFlipped = ref(false)
const isFinished = ref(false)
const isSubmitting = ref(false)
const reviewError = ref('')
const reviewedCount = ref(0)
const earnedXp = ref(0)
const lastIntervalDays = ref<number | null>(null)

const currentCard = computed(() => cards.value[currentIndex.value] || null)

const loadCards = async () => {
  loading.value = true
  errorMsg.value = ''
  reviewError.value = ''
  cards.value = []
  currentIndex.value = 0
  isFlipped.value = false
  isFinished.value = false
  reviewedCount.value = 0
  earnedXp.value = 0

  try {
    if (isDailyDue.value) {
      deckTitle.value = 'Ежедневное повторение (FSRS)'
      cards.value = await getDueCards()
    } else {
      const [deckInfo, deckCards] = await Promise.all([
        getDeck(deckId.value).catch(() => null),
        getDeckCards(deckId.value)
      ])
      if (deckInfo?.title) {
        deckTitle.value = deckInfo.title
      }
      cards.value = deckCards || []
    }
    cards.value = Array.from(new Map(cards.value.map(c => [c.id, c])).values())
  } catch (err: any) {
    errorMsg.value = err?.data?.detail || err?.message || 'Не удалось загрузить карточки'
  } finally {
    loading.value = false
  }
}

onMounted(loadCards)

const toggleFlip = () => {
  if (isSubmitting.value) return
  isFlipped.value = !isFlipped.value
}

const handleRating = async (rating: number) => {
  if (!currentCard.value || isSubmitting.value || isFinished.value) return
  isSubmitting.value = true
  reviewError.value = ''

  try {
    const res = await submitReview(currentCard.value.id, rating)
    if (res) {
      earnedXp.value += res.xp_earned || 10
      lastIntervalDays.value = res.interval_days
    }
  } catch (e: any) {
    reviewError.value = e?.data?.detail || 'Не удалось сохранить ответ. Попробуйте ещё раз.'
    isSubmitting.value = false
    return
  }

  reviewedCount.value++
  isFlipped.value = false

  if (currentIndex.value < cards.value.length - 1) {
    currentIndex.value++
  } else {
    isFinished.value = true
    try {
      confetti({
        particleCount: 100,
        spread: 70,
        origin: { y: 0.6 }
      })
    } catch {}
  }

  isSubmitting.value = false
}
</script>

<template>
  <div class="max-w-2xl mx-auto space-y-6">
    <!-- TOP BAR -->
    <div class="flex items-center justify-between gap-4">
      <NuxtLink :to="isDailyDue ? '/' : '/decks'" class="flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 transition">
        <UIcon name="i-heroicons-arrow-left" class="w-4 h-4" />
        {{ isDailyDue ? 'На главную' : $t('study.back_to_decks') }}
      </NuxtLink>

      <h1 class="text-sm font-bold text-slate-700 dark:text-slate-200 truncate">
        {{ deckTitle }}
      </h1>

      <div v-if="cards.length > 0 && !isFinished" class="text-xs font-bold text-indigo-600 dark:text-indigo-400 whitespace-nowrap">
        {{ currentIndex + 1 }} / {{ cards.length }}
      </div>
    </div>

    <!-- LOADING -->
    <div v-if="loading" class="bg-white dark:bg-slate-900 rounded-3xl p-12 text-center border border-slate-200 dark:border-slate-800 space-y-3">
      <div class="text-4xl animate-spin inline-block">⏳</div>
      <p class="text-sm text-slate-500">Загружаем карточки из базы данных...</p>
    </div>

    <!-- ERROR -->
    <div v-else-if="errorMsg" class="bg-red-50 dark:bg-red-950/30 rounded-3xl p-8 text-center border border-red-200 dark:border-red-900 space-y-4">
      <p class="text-red-600 dark:text-red-400 font-semibold">{{ errorMsg }}</p>
      <UButton to="/decks" color="primary">К списку колод</UButton>
    </div>

    <!-- EMPTY -->
    <div v-else-if="cards.length === 0" class="bg-white dark:bg-slate-900 rounded-3xl p-10 text-center border border-slate-200 dark:border-slate-800 space-y-4">
      <div class="text-5xl">🎉</div>
      <h2 class="text-xl font-black text-slate-900 dark:text-white">
        {{ isDailyDue ? 'Все карточки на сегодня уже повторены!' : 'В этой колоде пока нет карточек' }}
      </h2>
      <p class="text-sm text-slate-500">
        {{ isDailyDue ? 'Вы можете открыть любую колоду в разделе «Мои колоды» или создать новую.' : 'Добавьте карточки вручную или сгенерируйте из конспекта.' }}
      </p>
      <div class="flex justify-center gap-3">
        <UButton to="/decks" color="primary" class="font-bold">Мои колоды</UButton>
        <UButton to="/create/upload" variant="soft" color="indigo" class="font-bold">Загрузить PDF/DOCX</UButton>
      </div>
    </div>

    <!-- ACTIVE STUDY SESSION -->
    <template v-else-if="!isFinished && currentCard">
      <!-- PROGRESS BAR -->
      <div class="w-full bg-slate-200 dark:bg-slate-800 h-2.5 rounded-full overflow-hidden">
        <div
          class="bg-indigo-600 h-full transition-all duration-300"
          :style="{ width: `${((currentIndex + 1) / cards.length) * 100}%` }"
        ></div>
      </div>

      <div class="flex items-center justify-between text-xs text-slate-400">
        <span>Карточка {{ currentIndex + 1 }} из {{ cards.length }}</span>
        <span v-if="earnedXp > 0" class="text-amber-500 font-bold">+{{ earnedXp }} XP</span>
      </div>

      <FlipCard
        :key="currentCard.id"
        :front="currentCard.front"
        :back="currentCard.back"
        :hint="currentCard.hint"
        :example="currentCard.example || currentCard.extra_fields?.example"
        :is-flipped="isFlipped"
        @flip="toggleFlip"
      />

      <p v-if="reviewError" role="alert" class="text-red-600">{{ reviewError }}</p>
      <RatingButtons :disabled="isSubmitting || !isFlipped" @rate="handleRating" />
    </template>

    <!-- SESSION COMPLETED -->
    <div v-else class="text-center bg-white dark:bg-slate-900 p-10 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-xl space-y-6">
      <div class="text-6xl animate-bounce">🏆</div>
      <h2 class="text-2xl font-black text-slate-900 dark:text-white">
        {{ $t('study.completed') }}
      </h2>
      <p class="text-slate-500 text-sm max-w-sm mx-auto">
        Вы повторили <strong>{{ reviewedCount }}</strong> карточек и заработали <strong>+{{ earnedXp }} XP</strong>! Алгоритм FSRS обновил расписание повторений.
      </p>

      <div class="flex flex-wrap justify-center gap-3">
        <UButton @click="loadCards" size="lg" variant="soft" color="indigo" class="font-bold px-6">
          🔄 Повторить ещё раз
        </UButton>
        <UButton to="/decks" size="lg" color="primary" class="font-bold px-6">
          К списку колод
        </UButton>
        <UButton to="/" size="lg" variant="soft" color="gray" class="font-bold px-6">
          На главную
        </UButton>
      </div>
    </div>
  </div>
</template>
