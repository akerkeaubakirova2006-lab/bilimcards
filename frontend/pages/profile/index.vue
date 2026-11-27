<script setup lang="ts">
const { user } = useAuth()

const badges = [
  { name: 'Алғашқы қадам', desc: 'Первые 20 карточек', icon: '🌱', unlocked: true },
  { name: 'Қазақ тілі білгірі', desc: '100 слов на казахском', icon: '🇰🇿', unlocked: true },
  { name: 'Отты апта (7 дней)', desc: '7 дней обучения подряд', icon: '🔥', unlocked: true },
  { name: 'FSRS Мастер', desc: '95%+ удержание памяти', icon: '🧠', unlocked: false },
  { name: 'Ирбис досы', desc: 'Пройден квест Алматы', icon: '🐆', unlocked: false }
]
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <div class="bg-white dark:bg-slate-900 p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center gap-6">
      <div class="w-24 h-24 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center text-4xl text-white shadow-lg">
        🎓
      </div>

      <div class="space-y-1 text-center sm:text-left flex-1">
        <h1 class="text-2xl font-black text-slate-900 dark:text-white">
          {{ user?.username || 'Оқушы / Студент' }}
        </h1>
        <p class="text-xs text-slate-500">{{ user?.email || 'student@bilimcards.kz' }}</p>

        <div class="flex flex-wrap gap-2 pt-2 justify-center sm:justify-start">
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
            Деңгей: L{{ user?.level || 2 }}
          </span>
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-amber-50 dark:bg-amber-950 text-amber-600 dark:text-amber-400">
            XP: {{ user?.xp || 180 }}
          </span>
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950 text-emerald-600 dark:text-emerald-400">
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
