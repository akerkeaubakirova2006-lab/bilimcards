<script setup lang="ts">
import { onKeyStroke } from '@vueuse/core'

const emit = defineEmits<{
  (e: 'rate', rating: number): void
}>()

// Keyboard shortcuts: 1, 2, 3, 4
onKeyStroke('1', (e) => { e.preventDefault(); emit('rate', 1) })
onKeyStroke('2', (e) => { e.preventDefault(); emit('rate', 2) })
onKeyStroke('3', (e) => { e.preventDefault(); emit('rate', 3) })
onKeyStroke('4', (e) => { e.preventDefault(); emit('rate', 4) })
</script>

<template>
  <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 w-full max-w-xl mx-auto">
    <UButton
      color="red"
      variant="soft"
      size="lg"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="emit('rate', 1)"
    >
      <span class="text-sm">{{ $t('study.again') }}</span>
      <span class="text-[10px] text-red-500 font-normal">Интервал: 1 день</span>
    </UButton>

    <UButton
      color="amber"
      variant="soft"
      size="lg"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="emit('rate', 2)"
    >
      <span class="text-sm">{{ $t('study.hard') }}</span>
      <span class="text-[10px] text-amber-500 font-normal">Интервал: 2-3 дня</span>
    </UButton>

    <UButton
      color="emerald"
      variant="soft"
      size="lg"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="emit('rate', 3)"
    >
      <span class="text-sm">{{ $t('study.good') }}</span>
      <span class="text-[10px] text-emerald-500 font-normal">Интервал: 5-7 дней</span>
    </UButton>

    <UButton
      color="primary"
      variant="soft"
      size="lg"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="emit('rate', 4)"
    >
      <span class="text-sm">{{ $t('study.easy') }}</span>
      <span class="text-[10px] text-indigo-500 font-normal">Интервал: 14+ дней</span>
    </UButton>
  </div>
</template>
