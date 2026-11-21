<script setup lang="ts">
defineProps<{
  speech?: string
}>()
</script>

<template>
  <div class="flex items-center gap-4 bg-gradient-to-r from-amber-100 via-orange-50 to-yellow-100 dark:from-slate-800 dark:to-amber-950/40 p-4 rounded-3xl border-2 border-amber-300 dark:border-amber-700 shadow-md">
    <div class="relative w-20 h-20 flex-shrink-0 bg-white dark:bg-slate-700 rounded-full flex items-center justify-center text-5xl shadow-inner border-2 border-amber-400 animate-bounce">
      🐆
    </div>
    <div class="flex-1">
      <div class="inline-block px-2.5 py-0.5 bg-amber-500 text-white font-bold rounded-full text-xs uppercase tracking-wider mb-1">
        Барыс Ирбис
      </div>
      <p class="text-sm font-medium text-slate-800 dark:text-slate-100">
        {{ speech || $t('kids.irbis_greeting') }}
      </p>
    </div>
  </div>
</template>
