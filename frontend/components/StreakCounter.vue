<script setup lang="ts">
defineProps<{
  streak: number
}>()
</script>

<template>
  <div class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-orange-50 dark:bg-orange-950/40 border border-orange-200 dark:border-orange-800 text-orange-600 dark:text-orange-400 font-semibold text-sm shadow-sm">
    <span class="animate-bounce">🔥</span>
    <span>{{ streak }}</span>
    <span class="text-xs font-normal opacity-80">{{ $t('dashboard.streak') }}</span>
  </div>
</template>
