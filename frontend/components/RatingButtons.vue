<script setup lang="ts">
import { onKeyStroke } from '@vueuse/core'

const props = defineProps<{
  disabled?: boolean
}>()

const emit = defineEmits<{
  (e: 'rate', rating: number): void
}>()

const triggerRate = (rating: number) => {
  if (props.disabled) return
  emit('rate', rating)
}

onKeyStroke('1', (e) => { if (!props.disabled) { e.preventDefault(); triggerRate(1) } })
onKeyStroke('2', (e) => { if (!props.disabled) { e.preventDefault(); triggerRate(2) } })
onKeyStroke('3', (e) => { if (!props.disabled) { e.preventDefault(); triggerRate(3) } })
onKeyStroke('4', (e) => { if (!props.disabled) { e.preventDefault(); triggerRate(4) } })
</script>

<template>
  <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 w-full max-w-xl mx-auto">
    <UButton
      color="red"
      variant="soft"
      size="lg"
      :disabled="disabled"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="triggerRate(1)"
    >
      <span class="text-sm">{{ $t('study.again') }}</span>
      <span class="text-[10px] text-red-500 font-normal">Интервал: 1 день</span>
    </UButton>

    <UButton
      color="amber"
      variant="soft"
      size="lg"
      :disabled="disabled"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="triggerRate(2)"
    >
      <span class="text-sm">{{ $t('study.hard') }}</span>
      <span class="text-[10px] text-amber-500 font-normal">Интервал: 2-3 дня</span>
    </UButton>

    <UButton
      color="emerald"
      variant="soft"
      size="lg"
      :disabled="disabled"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="triggerRate(3)"
    >
      <span class="text-sm">{{ $t('study.good') }}</span>
      <span class="text-[10px] text-emerald-500 font-normal">Интервал: 5-7 дней</span>
    </UButton>

    <UButton
      color="primary"
      variant="soft"
      size="lg"
      :disabled="disabled"
      class="flex flex-col items-center justify-center py-3 font-semibold shadow-sm hover:shadow"
      @click="triggerRate(4)"
    >
      <span class="text-sm">{{ $t('study.easy') }}</span>
      <span class="text-[10px] text-indigo-500 font-normal">Интервал: 14+ дней</span>
    </UButton>
  </div>
</template>
