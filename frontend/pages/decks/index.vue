<script setup lang="ts">
const { fetchMyDecks } = useDeck()

const defaultDecks = [
  {
    id: 'deck-1',
    title: 'Қазақ тілі: Негізгі 100 сөз (A1)',
    description: 'Базалық лексика, сәлемдесу, сандар және отбасы мүшелері.',
    language: 'kk',
    audience: 'kids',
    card_count: 24,
    source_type: 'manual'
  },
  {
    id: 'deck-2',
    title: 'English Vocabulary (IELTS Academic)',
    description: 'High-frequency academic terms with collocations and synonyms.',
    language: 'en',
    audience: 'student',
    card_count: 35,
    source_type: 'ai'
  },
  {
    id: 'deck-3',
    title: 'Конспект: Биология және Генетика',
    description: 'ДНҚ, РНҚ, жасуша құрылысы және Мендель заңдары (PDF конспект).',
    language: 'kk',
    audience: 'student',
    card_count: 18,
    source_type: 'pdf'
  }
]

const decks = ref<any[]>(defaultDecks)

onMounted(async () => {
  try {
    const fetched = await fetchMyDecks()
    if (fetched && fetched.length > 0) {
      decks.value = [...fetched, ...defaultDecks]
    }
  } catch {}
})
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-6">
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white">
          {{ $t('nav.my_decks') }}
        </h1>
        <p class="text-sm text-slate-500">
          Управляйте вашими обучающими карточками и отслеживайте прогресс
        </p>
      </div>

      <div class="flex gap-2">
        <UButton to="/create/upload" color="primary" class="font-bold">
          + Загрузить PDF / Word
        </UButton>
      </div>
    </div>

    <!-- DECKS GRID -->
    <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
      <div 
        v-for="d in decks" 
        :key="d.id"
        class="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition flex flex-col justify-between space-y-4"
      >
        <div class="space-y-2">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400">
              {{ d.language.toUpperCase() }}
            </span>
            <span class="text-xs text-slate-400 font-medium">
              {{ d.card_count }} карточек
            </span>
          </div>

          <h3 class="font-extrabold text-lg text-slate-900 dark:text-white line-clamp-1">
            {{ d.title }}
          </h3>
          <p class="text-xs text-slate-500 line-clamp-2">
            {{ d.description }}
          </p>
        </div>

        <div class="pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
          <span class="text-xs text-slate-400">
            {{ d.audience === 'kids' ? '🧒 Kids' : '🎓 Студент' }}
          </span>

          <UButton 
            :to="`/study/${d.id}`" 
            size="sm" 
            color="primary" 
            class="font-bold rounded-xl"
          >
            Учить 🚀
          </UButton>
        </div>
      </div>
    </div>
  </div>
</template>
