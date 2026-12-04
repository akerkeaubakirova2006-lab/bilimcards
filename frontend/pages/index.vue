<script setup lang="ts">
const { user } = useAuth()
const { getStats } = useStudy()
const { fetchMyDecks } = useDeck()

const stats = ref({
  total_cards_studied: 0,
  cards_due_today: 0,
  current_streak: 0,
  xp: 0,
  level: 1,
  retention_rate: 1.0
})

const myDecks = ref<any[]>([])
const loading = ref(true)
const loadError = ref('')

onMounted(async () => {
  try {
    const [s, decks] = await Promise.all([
      getStats(),
      fetchMyDecks().catch(() => [])
    ])
    if (s) stats.value = s
    myDecks.value = decks || []
  } catch (e: any) {
    loadError.value = e?.data?.detail || 'Не удалось загрузить статистику. Обновите страницу.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="space-y-8">
    <p v-if="loadError" role="alert" class="text-red-600">{{ loadError }}</p>
    <!-- HERO STATS HEADER -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 bg-white dark:bg-slate-900 p-6 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm">
      <div>
        <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white">
          {{ $t('dashboard.welcome') }}, <span class="text-indigo-600 dark:text-indigo-400">{{ user?.username || 'Оқушы' }}</span>! 👋
        </h1>
        <p class="text-sm text-slate-500 mt-1">
          Изучено карточек: <strong>{{ stats.total_cards_studied }}</strong> · Удержание знаний: <strong>{{ Math.round((stats.retention_rate || 1) * 100) }}%</strong>
        </p>
      </div>

      <div class="flex items-center gap-4">
        <StreakCounter :streak="stats.current_streak" />
        <XPBar :xp="stats.xp" :level="stats.level" />
      </div>
    </div>

    <!-- DAILY STUDY CALLOUT -->
    <div class="relative overflow-hidden bg-gradient-to-r from-indigo-600 to-purple-700 text-white p-8 rounded-3xl shadow-lg flex flex-col md:flex-row items-center justify-between gap-6">
      <div class="space-y-2 text-center md:text-left">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/20 text-xs font-semibold backdrop-blur-sm">
          <span>🎯 {{ $t('dashboard.due_today') }}</span>
        </div>
        <h2 class="text-3xl sm:text-4xl font-black">
          <span v-if="loading">Загрузка...</span>
          <span v-else>{{ stats.cards_due_today }} {{ $t('dashboard.cards_count') }}</span>
        </h2>
        <p class="text-indigo-100 text-sm max-w-md">
          <template v-if="stats.cards_due_today > 0">
            Повторение по алгоритму FSRS займёт всего несколько минут. Сохраните 90%+ знаний!
          </template>
          <template v-else>
            На сегодня все карточки повторены! Выберите колоду или загрузите новый конспект.
          </template>
        </p>
      </div>

      <div class="flex gap-3">
        <UButton
          v-if="!loadError && stats.cards_due_today > 0 && !loading"
          to="/study/due"
          size="xl"
          class="bg-white text-indigo-700 hover:bg-slate-100 font-bold px-8 shadow-md rounded-2xl"
        >
          🚀 Начать повторение
        </UButton>
        <UButton
          v-else
          to="/decks"
          size="xl"
          class="bg-white text-indigo-700 hover:bg-slate-100 font-bold px-8 shadow-md rounded-2xl"
        >
          📚 К моим колодам
        </UButton>
      </div>
    </div>

    <!-- QUICK ACTIONS -->
    <div>
      <h3 class="text-lg font-bold mb-4 text-slate-900 dark:text-white">
        {{ $t('dashboard.quick_actions') }}
      </h3>
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <NuxtLink
          to="/create/upload"
          class="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:border-indigo-400 dark:hover:border-indigo-600 shadow-sm hover:shadow-md transition flex flex-col gap-2 group"
        >
          <div class="w-12 h-12 rounded-xl bg-indigo-50 dark:bg-indigo-950/50 flex items-center justify-center text-2xl group-hover:scale-110 transition">
            📄
          </div>
          <h4 class="font-bold text-slate-900 dark:text-white">{{ $t('dashboard.action_pdf') }}</h4>
          <p class="text-xs text-slate-500">
            Загрузите конспект в PDF или DOCX — Gemini AI создаст карточки за секунды.
          </p>
        </NuxtLink>

        <NuxtLink
          to="/languages/kazakh"
          class="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:border-emerald-400 dark:hover:border-emerald-600 shadow-sm hover:shadow-md transition flex flex-col gap-2 group"
        >
          <div class="w-12 h-12 rounded-xl bg-emerald-50 dark:bg-emerald-950/50 flex items-center justify-center text-2xl group-hover:scale-110 transition">
            🇰🇿
          </div>
          <h4 class="font-bold text-slate-900 dark:text-white">Қазақ тілі орталығы</h4>
          <p class="text-xs text-slate-500">
            Словари, кириллица и латиница, пословицы, озвучка и разговорные карточки.
          </p>
        </NuxtLink>

        <NuxtLink
          to="/kids"
          class="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:border-amber-400 dark:hover:border-amber-600 shadow-sm hover:shadow-md transition flex flex-col gap-2 group"
        >
          <div class="w-12 h-12 rounded-xl bg-amber-50 dark:bg-amber-950/50 flex items-center justify-center text-2xl group-hover:scale-110 transition">
            🐆
          </div>
          <h4 class="font-bold text-slate-900 dark:text-white">{{ $t('kids.title') }}</h4>
          <p class="text-xs text-slate-500">
            Мини-игры, барс Ирбис, награды и квест по Казахстану.
          </p>
        </NuxtLink>
      </div>
    </div>

    <!-- RECENT DECKS -->
    <div v-if="myDecks.length > 0">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-bold text-slate-900 dark:text-white">
          {{ $t('dashboard.recent_decks') }}
        </h3>
        <NuxtLink to="/decks" class="text-xs font-bold text-indigo-600 dark:text-indigo-400 hover:underline">
          Все колоды ({{ myDecks.length }}) →
        </NuxtLink>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div
          v-for="d in myDecks.slice(0, 3)"
          :key="d.id"
          class="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col justify-between gap-3"
        >
          <div>
            <div class="flex items-center justify-between text-xs mb-1">
              <span class="font-bold uppercase px-2 py-0.5 rounded bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
                {{ d.language.toUpperCase() }}
              </span>
              <span class="text-slate-400">{{ d.card_count }} карточек</span>
            </div>
            <h4 class="font-bold text-slate-900 dark:text-white line-clamp-1">{{ d.title }}</h4>
            <p class="text-xs text-slate-500 line-clamp-2 mt-1">{{ d.description }}</p>
          </div>
          <div class="flex gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
            <UButton :to="`/decks/${d.id}`" size="xs" variant="soft" color="gray" class="flex-1 justify-center">
              Карточки
            </UButton>
            <UButton :to="`/study/${d.id}`" size="xs" color="primary" class="flex-1 justify-center font-bold">
              Учить 🚀
            </UButton>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
