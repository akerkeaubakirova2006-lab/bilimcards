<script setup lang="ts">
const { generateFromFile } = useAI()

const selectedFile = ref<File | null>(null)
const mode = ref('academic')
const language = ref('ru')
const audience = ref('student')
const cardCount = ref(10)

const isGenerating = ref(false)
const errorMessage = ref('')

const handleFileSelect = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    selectedFile.value = target.files[0]
    errorMessage.value = ''
  }
}

const handleDrop = (e: DragEvent) => {
  if (e.dataTransfer && e.dataTransfer.files[0]) {
    selectedFile.value = e.dataTransfer.files[0]
    errorMessage.value = ''
  }
}

const startGeneration = async () => {
  if (!selectedFile.value || isGenerating.value) return
  isGenerating.value = true
  errorMessage.value = ''
  try {
    const res = await generateFromFile(selectedFile.value, {
      mode: mode.value,
      language: language.value,
      card_count: cardCount.value,
      target_audience: audience.value,
      save_to_db: true
    })
    if (!res.deck_id) throw new Error("Сервер не сохранил колоду")
    await navigateTo(`/decks/${res.deck_id}`)
  } catch (err: any) {
    const detail = typeof err?.data?.detail === 'string' ? err.data.detail : 'Проверьте файл и параметры генерации'
    errorMessage.value = 'Ошибка генерации: ' + detail
  } finally {
    isGenerating.value = false
  }
}

</script>

<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <div>
      <h1 class="text-3xl font-extrabold text-slate-900 dark:text-white">
        {{ $t('create.upload_title') }}
      </h1>
      <p class="text-sm text-slate-500 mt-1">
        Загрузите конспект лекции, методичку или учебник в PDF / DOCX формате. ИИ Gemini извлечет главные термины, создаст карточки и сразу сохранит их в «Мои колоды».
      </p>
    </div>

    <!-- DROP ZONE -->
    <div
      class="border-2 border-dashed border-indigo-200 dark:border-indigo-900 rounded-3xl p-10 text-center hover:border-indigo-500 transition cursor-pointer bg-white dark:bg-slate-900"
      @dragover.prevent
      @drop.prevent="handleDrop"
      @click="($refs.fileInput as HTMLInputElement)?.click()"
    >
      <input
        ref="fileInput"
        type="file"
        accept=".pdf,.docx,.txt,.md"
        class="hidden"
        @change="handleFileSelect"
      />

      <div class="w-16 h-16 rounded-2xl bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400 mx-auto flex items-center justify-center text-3xl mb-4">
        📂
      </div>

      <div v-if="selectedFile" class="space-y-1">
        <p class="text-base font-bold text-slate-800 dark:text-slate-100">
          Выбран файл: <span class="text-indigo-600 dark:text-indigo-400">{{ selectedFile.name }}</span>
        </p>
        <p class="text-xs text-slate-400">
          {{ (selectedFile.size / 1024 / 1024).toFixed(2) }} МБ
        </p>
      </div>
      <div v-else class="space-y-1">
        <p class="text-base font-bold text-slate-800 dark:text-slate-100">
          {{ $t('create.drag_drop') }}
        </p>
        <p class="text-xs text-slate-400">
          Поддерживаются форматы: PDF, Word (DOCX), Markdown, TXT
        </p>
      </div>
    </div>

    <!-- SETTINGS -->
    <div class="grid grid-cols-1 sm:grid-cols-4 gap-4 bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800">
      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Режим генерации</label>
        <select v-model="mode" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option value="academic">📚 Академический</option>
          <option value="kids">🧒 Детский (простые слова)</option>
          <option value="language">🌍 Языковой (словарь)</option>
          <option value="test">🧪 Тестовый (Q&A)</option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Язык карточек</label>
        <select v-model="language" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option value="kk">🇰🇿 Қазақша</option>
          <option value="ru">🇷🇺 Русский</option>
          <option value="en">🇬🇧 English</option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Аудитория</label>
        <select v-model="audience" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option value="student">Студенты / Взрослые</option>
          <option value="kids">Дети (Kids Mode)</option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Количество карточек</label>
        <select v-model.number="cardCount" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option :value="5">5 карточек (экспресс)</option>
          <option :value="10">10 карточек (стандарт)</option>
          <option :value="15">15 карточек (расширенный)</option>
          <option :value="20">20 карточек (полный)</option>
        </select>
      </div>
    </div>

    <div v-if="errorMessage" class="p-4 rounded-2xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 text-sm text-red-700 dark:text-red-300">
      {{ errorMessage }}
    </div>

    <div class="flex justify-end items-center gap-4">
      <span v-if="isGenerating" class="text-xs text-indigo-600 dark:text-indigo-400 animate-pulse font-medium">
        {{ $t('create.generating') }}
      </span>
      <UButton
        size="xl"
        color="primary"
        :loading="isGenerating"
        :disabled="!selectedFile || isGenerating"
        @click="startGeneration"
        class="font-bold px-8 shadow-md"
      >
        ✨ {{ $t('create.generate_btn') }}
      </UButton>
    </div>

  </div>
</template>
