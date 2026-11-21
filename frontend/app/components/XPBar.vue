<script setup lang="ts">
const props = defineProps<{
  xp: number
  level: number
}>()

const currentLevelXp = computed(() => props.xp % 100)
</script>

<template>
  <div class="flex items-center gap-3">
    <div class="flex items-center justify-center w-8 h-8 rounded-full bg-indigo-600 text-white font-bold text-xs shadow-md">
      L{{ level }}
    </div>
    <div class="flex-1 min-w-[120px]">
      <div class="flex justify-between text-xs mb-1 font-medium text-slate-600 dark:text-slate-300">
        <span>{{ xp }} XP</span>
        <span>{{ 100 - currentLevelXp }} XP до L{{ level + 1 }}</span>
      </div>
      <div class="w-full bg-slate-200 dark:bg-slate-700 h-2 rounded-full overflow-hidden">
        <div 
          class="bg-gradient-to-r from-indigo-500 to-purple-600 h-full rounded-full transition-all duration-500"
          :style="{ width: `${currentLevelXp}%` }"
        ></div>
      </div>
    </div>
  </div>
</template>
