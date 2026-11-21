<script setup lang="ts">
const { locale, setLocale, locales } = useI18n()

const availableLocales = computed(() => {
  return [
    { label: '🇰🇿 Қазақша', value: 'kk' },
    { label: '🇷🇺 Русский', value: 'ru' },
    { label: '🇬🇧 English', value: 'en' }
  ]
})
</script>

<template>
  <div class="flex items-center gap-1">
    <UButton
      v-for="l in availableLocales"
      :key="l.value"
      :variant="locale === l.value ? 'solid' : 'ghost'"
      color="gray"
      size="xs"
      class="rounded-lg text-xs"
      @click="setLocale(l.value)"
    >
      {{ l.label }}
    </UButton>
  </div>
</template>
