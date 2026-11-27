<script setup lang="ts">
const publicDecks = [
  {
    title: 'ҰБТ / ЕНТ — Қазақстан тарихы',
    description: 'Негізгі даталар, шайқастар, хандар мен билер.',
    author: 'bilim_ustaz',
    cards: 120,
    language: 'kk',
    likes: 342
  },
  {
    title: 'IELTS Band 7.5+ Vocabulary & Idioms',
    description: 'Essential collocations, topic-specific vocabulary and advanced idioms.',
    author: 'english_pro',
    cards: 210,
    language: 'en',
    likes: 580
  },
  {
    title: 'Биология: Анатомия человека',
    description: 'Строение органов, кровеносная и нервная система для студентов медиков.',
    author: 'med_student',
    cards: 85,
    language: 'ru',
    likes: 194
  }
]
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-6">
    <div class="space-y-1">
      <h1 class="text-3xl font-black text-slate-900 dark:text-white">
        {{ $t('nav.library') }}
      </h1>
      <p class="text-sm text-slate-500">
        Открытые колоды, созданные сообществом учителей и студентов
      </p>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
      <div 
        v-for="(deck, idx) in publicDecks" 
        :key="idx"
        class="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition flex flex-col justify-between space-y-4"
      >
        <div class="space-y-2">
          <div class="flex items-center justify-between text-xs">
            <span class="font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
              {{ deck.language.toUpperCase() }}
            </span>
            <span class="text-slate-400">❤️ {{ deck.likes }}</span>
          </div>

          <h3 class="font-bold text-lg text-slate-900 dark:text-white">{{ deck.title }}</h3>
          <p class="text-xs text-slate-500">{{ deck.description }}</p>
        </div>

        <div class="pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
          <span class="text-xs text-slate-400">📚 {{ deck.cards }} карт</span>
          <UButton to="/study/default" size="sm" color="primary" class="font-bold rounded-xl">
            Изучить
          </UButton>
        </div>
      </div>
    </div>
  </div>
</template>
