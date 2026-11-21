<script setup lang="ts">
const props = defineProps<{
  front: string
  back: string
  hint?: string
  example?: string
  isFlipped: boolean
}>()

const emit = defineEmits<{
  (e: 'flip'): void
}>()

const speakText = (text: string) => {
  if ('speechSynthesis' in window) {
    const utterance = new SpeechSynthesisUtterance(text)
    window.speechSynthesis.speak(utterance)
  }
}
</script>

<template>
  <div 
    class="w-full max-w-xl mx-auto h-80 perspective-1000 cursor-pointer select-none"
    @click="emit('flip')"
  >
    <div 
      class="relative w-full h-full duration-500 transform-style-3d transition-transform shadow-xl rounded-2xl"
      :class="{ 'rotate-y-180': isFlipped }"
    >
      <!-- FRONT SIDE -->
      <div 
        class="absolute w-full h-full backface-hidden rounded-2xl p-8 flex flex-col justify-between items-center bg-gradient-to-br from-white to-slate-50 dark:from-slate-900 dark:to-slate-800 border-2 border-indigo-100 dark:border-indigo-900/40 text-center"
      >
        <div class="w-full flex justify-between items-center text-xs text-slate-400">
          <span class="flex items-center gap-1">
            <UIcon name="i-heroicons-light-bulb" class="w-4 h-4 text-amber-500" />
            {{ hint ? 'Подсказка доступна' : 'Вопрос / Термин' }}
          </span>
          <button 
            type="button"
            @click.stop="speakText(front)"
            class="p-1 rounded-full hover:bg-slate-100 dark:hover:bg-slate-800 transition"
            title="Озвучить"
          >
            <UIcon name="i-heroicons-speaker-wave" class="w-4 h-4 text-indigo-500" />
          </button>
        </div>

        <div class="my-auto">
          <h2 class="text-2xl sm:text-3xl font-bold text-slate-800 dark:text-slate-100 leading-relaxed">
            {{ front }}
          </h2>
          <p v-if="hint" class="mt-3 text-sm text-amber-600 dark:text-amber-400 italic">
            💡 {{ hint }}
          </p>
        </div>

        <div class="text-xs text-slate-400 flex items-center gap-1.5 animate-pulse">
          <UIcon name="i-heroicons-arrow-path" class="w-3.5 h-3.5" />
          {{ $t('study.flip_hint') }}
        </div>
      </div>

      <!-- BACK SIDE -->
      <div 
        class="absolute w-full h-full backface-hidden rotate-y-180 rounded-2xl p-8 flex flex-col justify-between items-center bg-gradient-to-br from-indigo-50 to-purple-50 dark:from-slate-900 dark:to-purple-950/40 border-2 border-indigo-300 dark:border-indigo-700 text-center"
      >
        <div class="w-full flex justify-between items-center text-xs text-slate-400">
          <span class="text-emerald-600 dark:text-emerald-400 font-medium">Ответ / Определение</span>
          <button 
            type="button"
            @click.stop="speakText(back)"
            class="p-1 rounded-full hover:bg-slate-200 dark:hover:bg-slate-800 transition"
            title="Озвучить"
          >
            <UIcon name="i-heroicons-speaker-wave" class="w-4 h-4 text-emerald-500" />
          </button>
        </div>

        <div class="my-auto">
          <p class="text-xl sm:text-2xl font-semibold text-slate-900 dark:text-slate-100 leading-relaxed">
            {{ back }}
          </p>
          <p v-if="example" class="mt-3 text-xs sm:text-sm text-slate-500 dark:text-slate-400 italic">
            "{{ example }}"
          </p>
        </div>

        <div class="text-xs text-indigo-500">
          Оцените, насколько легко было вспомнить 👇
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.perspective-1000 {
  perspective: 1000px;
}
.transform-style-3d {
  transform-style: preserve-3d;
}
.backface-hidden {
  backface-visibility: hidden;
}
.rotate-y-180 {
  transform: rotateY(180deg);
}
</style>
