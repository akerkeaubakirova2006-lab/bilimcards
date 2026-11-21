<script setup lang="ts">
import confetti from 'canvas-confetti'

const cities = [
  { name: 'Алматы', emoji: '🍎', task: 'Үй жануарлары (Домашние животные)', stars: 3, unlocked: true },
  { name: 'Астана', emoji: '🏛️', task: 'Түстер мен пішіндер (Цвета и формы)', stars: 2, unlocked: true },
  { name: 'Шымкент', emoji: '☀️', task: 'Жемістер мен көкөністер (Фрукты)', stars: 0, unlocked: false },
  { name: 'Бурабай', emoji: '🌲', task: 'Орман аңдары (Лесные звери)', stars: 0, unlocked: false }
]

const celebration = () => {
  confetti({
    particleCount: 80,
    spread: 60
  })
}
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <KidsMascot speech="Сәлем, кішкентай дос! Менің атым — Ирбис 🐆 Біз бүгін Қазақстан қалалары бойынша саяхаттаймыз және жаңа сөздер үйренеміз!" />

    <div class="space-y-4">
      <h2 class="text-2xl font-black text-slate-900 dark:text-white flex items-center gap-2">
        <span>🏔️</span>
        <span>{{ $t('kids.journey_map') }}</span>
      </h2>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div 
          v-for="(city, idx) in cities" 
          :key="idx"
          class="p-6 rounded-3xl border-2 transition relative overflow-hidden"
          :class="city.unlocked ? 'bg-gradient-to-br from-amber-50 to-orange-50 dark:from-slate-900 dark:to-amber-950/40 border-amber-300 dark:border-amber-700 shadow-md' : 'bg-slate-100 dark:bg-slate-800 border-dashed border-slate-300 opacity-60'"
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
              {{ '⭐'.repeat(city.stars) || '✨' }}
            </div>
            <div v-else class="text-slate-400 text-sm">
              🔒 Жабық
            </div>
          </div>

          <div class="mt-4 pt-4 border-t border-amber-200 dark:border-amber-900 flex justify-end" v-if="city.unlocked">
            <UButton 
              size="sm" 
              color="amber" 
              class="font-black rounded-xl shadow"
              @click="celebration"
            >
              Ойнау! 🎮
            </UButton>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
