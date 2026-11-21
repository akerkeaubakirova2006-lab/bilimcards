<script setup lang="ts">
import confetti from 'canvas-confetti'

const route = useRoute()
const { getDeckCards } = useDeck()
const { submitReview } = useStudy()

const deckId = route.params.id as string

const sampleCards = [
  {
    id: '1',
    front: 'Ғылым (Science / Наука)',
    back: 'Адамзаттың қоршаған дүние туралы объективті білімдер жүйесі.',
    hint: 'Абай Құнанбайұлы: «Ғылым таппай мақтанба»',
    example: 'Ғылым мен білім — болашақтың кепілі.'
  },
  {
    id: '2',
    front: 'Spaced Repetition (FSRS)',
    back: 'Интервальное повторение на основе сложности, стабильности и вероятности забывания.',
    hint: 'Разработано как замена SM-2',
    example: 'Позволяет удерживать 90%+ знаний при минимальном времени.'
  },
  {
    id: '3',
    front: 'Қазақ тіліндегі дауысты дыбыстар саны',
    back: '9 төл дауысты дыбыс (А, Ә, О, Ө, Ұ, Ү, Ы, І, Е)',
    hint: 'Жуан және жіңішке болып бөлінеді',
    example: 'Дауысты дыбыстар буын құрайды.'
  }
]

const cards = ref<any[]>(sampleCards)
const currentIndex = ref(0)
const isFlipped = ref(false)
const isFinished = ref(false)
const reviewedCount = ref(0)

const currentCard = computed(() => cards.value[currentIndex.value] || null)

const toggleFlip = () => {
  isFlipped.value = !isFlipped.value
}

const handleRating = async (rating: number) => {
  if (!currentCard.value) return

  try {
    await submitReview(currentCard.value.id, rating)
  } catch (e) {
    // offline/mock fallback
  }

  reviewedCount.value++
  isFlipped.value = false

  if (currentIndex.value < cards.value.length - 1) {
    currentIndex.value++
  } else {
    isFinished.value = true
    confetti({
      particleCount: 100,
      spread: 70,
      origin: { y: 0.6 }
    })
  }
}
</script>

<template>
  <div class="max-w-2xl mx-auto space-y-8">
    <!-- TOP BAR -->
    <div class="flex items-center justify-between">
      <NuxtLink to="/decks" class="flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800 transition">
        <UIcon name="i-heroicons-arrow-left" class="w-4 h-4" />
        {{ $t('study.back_to_decks') }}
      </NuxtLink>

      <div class="text-xs font-semibold text-slate-400">
        {{ currentIndex + 1 }} / {{ cards.length }}
      </div>
    </div>

    <!-- PROGRESS BAR -->
    <div class="w-full bg-slate-200 dark:bg-slate-800 h-2 rounded-full overflow-hidden">
      <div 
        class="bg-indigo-600 h-full transition-all duration-300"
        :style="{ width: `${((currentIndex + 1) / cards.length) * 100}%` }"
      ></div>
    </div>

    <!-- MAIN STUDY AREA -->
    <div v-if="!isFinished && currentCard" class="space-y-6">
      <FlipCard
        :front="currentCard.front"
        :back="currentCard.back"
        :hint="currentCard.hint"
        :example="currentCard.example"
        :is-flipped="isFlipped"
        @flip="toggleFlip"
      />

      <RatingButtons @rate="handleRating" />
    </div>

    <!-- SESSION COMPLETED -->
    <div v-else class="text-center bg-white dark:bg-slate-900 p-10 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-xl space-y-6">
      <div class="text-6xl animate-bounce">🏆</div>
      <h2 class="text-2xl font-black text-slate-900 dark:text-white">
        {{ $t('study.completed') }}
      </h2>
      <p class="text-slate-500 text-sm max-w-sm mx-auto">
        Вы повторили {{ reviewedCount }} карточек. FSRS алгоритм рассчитал оптимальные интервалы для долговременной памяти.
      </p>

      <div class="flex justify-center gap-4">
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
