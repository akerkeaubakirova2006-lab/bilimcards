<script setup lang="ts">
const activeTab = ref('words')
const isLatinMode = ref(false)

const kazakhVocabulary = [
  { cyrillic: 'Мектеп', latin: 'Mektep', ru: 'Школа', en: 'School', example: 'Мен жаңа мектепке барамын.' },
  { cyrillic: 'Кітап', latin: 'Kıtap', ru: 'Книга', en: 'Book', example: 'Кітап — білім бұлағы.' },
  { cyrillic: 'Ұстаз', latin: 'Ustaz', ru: 'Учитель', en: 'Teacher', example: 'Ұстаз — ұлағатты тұлға.' },
  { cyrillic: 'Достық', latin: 'Dostyq', ru: 'Дружба', en: 'Friendship', example: 'Шын достық ешқашан үзілмейді.' },
  { cyrillic: 'Отан', latin: 'Otan', ru: 'Родина', en: 'Homeland', example: 'Отан отбасынан басталады.' },
  { cyrillic: 'Денсаулық', latin: 'Densaulyq', ru: 'Здоровье', en: 'Health', example: 'Бірінші байлық — денсаулық.' }
]

const speakKazakh = (text: string) => {
  if ('speechSynthesis' in window) {
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'kk-KZ'
    window.speechSynthesis.speak(utterance)
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-2">
          <span>🇰🇿</span>
          <span>Қазақ тілін үйрену орталығы</span>
        </h1>
        <p class="text-sm text-slate-500 mt-1">
          Казахский язык для детей, школьников и начинающих. Произношение, кириллица и латиница.
        </p>
      </div>

      <div class="flex items-center gap-2 bg-white dark:bg-slate-900 p-1.5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm text-xs">
        <span :class="{ 'font-bold text-indigo-600': !isLatinMode }">Кириллица</span>
        <UToggle v-model="isLatinMode" />
        <span :class="{ 'font-bold text-indigo-600': isLatinMode }">Латын әліпбиі</span>
      </div>
    </div>

    <!-- TABS -->
    <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
      <div 
        v-for="(item, idx) in kazakhVocabulary" 
        :key="idx"
        class="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition space-y-3"
      >
        <div class="flex justify-between items-start">
          <h3 class="text-2xl font-black text-indigo-600 dark:text-indigo-400">
            {{ isLatinMode ? item.latin : item.cyrillic }}
          </h3>
          <button 
            @click="speakKazakh(item.cyrillic)"
            class="p-2 rounded-full bg-indigo-50 dark:bg-indigo-950/50 text-indigo-600 dark:text-indigo-400 hover:scale-110 transition"
            title="Тыңдау (Озвучить)"
          >
            🔊
          </button>
        </div>

        <div class="space-y-1 text-sm">
          <div class="text-slate-800 dark:text-slate-200 font-medium">🇷🇺 {{ item.ru }}</div>
          <div class="text-slate-500 text-xs">🇬🇧 {{ item.en }}</div>
        </div>

        <div class="pt-2 border-t border-slate-100 dark:border-slate-800 text-xs italic text-slate-400">
          "{{ item.example }}"
        </div>
      </div>
    </div>

    <!-- CALLOUT FOR KIDS -->
    <div class="p-6 rounded-3xl bg-gradient-to-r from-emerald-500 to-teal-600 text-white flex items-center justify-between">
      <div>
        <h3 class="text-xl font-bold">Хотите изучать язык в формате игр?</h3>
        <p class="text-emerald-100 text-xs mt-1">Перейдите в детский режим с барсом Ирбисом и викторинами.</p>
      </div>
      <UButton to="/kids" size="lg" class="bg-white text-emerald-800 hover:bg-slate-100 font-bold">
        В детский режим 🐆
      </UButton>
    </div>
  </div>
</template>
