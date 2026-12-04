<script setup lang="ts">
const { user } = useAuth()
const { getStats } = useStudy()

const stats = ref({
  total_cards_studied: 0,
  cards_due_today: 0,
  current_streak: 0,
  xp: 0,
  level: 1,
  retention_rate: 1.0
})

onMounted(async () => {
  const s = await getStats()
  if (s) stats.value = s
})

const currentXp = computed(() => user.value?.xp ?? stats.value.xp)
const currentLevel = computed(() => user.value?.level ?? stats.value.level)

const badges = computed(() => [
  { name: 'Алғашқы қадам', desc: 'Первые 5 повторений', icon: '🌱', unlocked: stats.value.total_cards_studied >= 5 },
  { name: 'Қазақ тілі білгірі', desc: 'Активный ученик', icon: '🇰🇿', unlocked: currentXp.value >= 50 },
  { name: 'Отты апта (7 дней)', desc: '7 дней обучения подряд', icon: '🔥', unlocked: stats.value.current_streak >= 7 },
  { name: 'FSRS Мастер', desc: '90%+ удержание памяти', icon: '🧠', unlocked: stats.value.total_cards_studied >= 10 && stats.value.retention_rate >= 0.9 },
  { name: 'Ирбис досы', desc: 'Набрано 150+ XP', icon: '🐆', unlocked: currentXp.value >= 150 }
])
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <div class="bg-white dark:bg-slate-900 p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center gap-6">
      <div class="w-24 h-24 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center text-4xl text-white shadow-lg">
        🎓
      </div>

      <div class="space-y-1 text-center sm:text-left flex-1">
        <h1 class="text-2xl font-black text-slate-900 dark:text-white">
          {{ user?.username || 'Оқушы / Гость' }}
        </h1>
        <p class="text-xs text-slate-500">{{ user?.email || 'Гостевая сессия (данные сохраняются в БД)' }}</p>

        <div class="flex flex-wrap gap-2 pt-2 justify-center sm:justify-start">
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
            Деңгей: L{{ currentLevel }}
          </span>
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-amber-50 dark:bg-amber-950 text-amber-600 dark:text-amber-400">
            XP: {{ currentXp }}
          </span>
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950 text-emerald-600 dark:text-emerald-400">
            Повторено: {{ stats.total_cards_studied }}
          </span>
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-purple-50 dark:bg-purple-950 text-purple-600 dark:text-purple-400">
            Роль: {{ user?.role || 'student' }}
          </span>
        </div>
      </div>
    </div>

    <!-- ACHIEVEMENTS -->
    <div class="space-y-4">
      <h2 class="text-xl font-bold text-slate-900 dark:text-white">
        🏆 Жетістіктер мен медальдар (Достижения)
      </h2>

      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
        <div
          v-for="(badge, idx) in badges"
          :key="idx"
          class="p-4 rounded-2xl border transition flex items-center gap-4"
          :class="badge.unlocked ? 'bg-white dark:bg-slate-900 border-indigo-200 dark:border-indigo-900 shadow-sm' : 'bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-800 opacity-50'"
        >
          <div class="text-3xl">{{ badge.icon }}</div>
          <div>
            <h4 class="font-bold text-sm text-slate-900 dark:text-white">{{ badge.name }}</h4>
            <p class="text-xs text-slate-500">{{ badge.desc }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
