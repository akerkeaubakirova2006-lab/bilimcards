<script setup lang="ts">
const { generateFromFile } = useAI()
const { createDeck, addCardsBatch } = useDeck()

const selectedFile = ref<File | null>(null)
const mode = ref('academic')
const language = ref('ru')
const audience = ref('student')
const cardCount = ref(10)

const isGenerating = ref(false)
const generatedDeck = ref<any | null>(null)
const isSaving = ref(false)

const handleFileSelect = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    selectedFile.value = target.files[0]
  }
}

const handleDrop = (e: DragEvent) => {
  if (e.dataTransfer && e.dataTransfer.files[0]) {
    selectedFile.value = e.dataTransfer.files[0]
  }
}

const startGeneration = async () => {
  if (!selectedFile.value) return
  isGenerating.value = true
  try {
    const res = await generateFromFile(selectedFile.value, {
      mode: mode.value,
      language: language.value,
      card_count: cardCount.value,
      target_audience: audience.value
    })
    generatedDeck.value = res
  } catch (err: any) {
    alert('Ошибка генерации: ' + (err.message || 'Проверьте файл'))
  } finally {
    isGenerating.value = false
  }
}

const { isAuthenticated } = useAuth()

const saveGeneratedDeck = async () => {
  if (!generatedDeck.value) return
  if (!isAuthenticated.value) {
    if (confirm('Для сохранения колоды в ваш профиль необходимо войти в аккаунт. Перейти на страницу входа?')) {
      navigateTo('/auth/login')
    }
    return
  }
  isSaving.value = true
  try {
    const deck = await createDeck({
      title: generatedDeck.value.title,
      description: generatedDeck.value.description,
      source_type: 'pdf',
      language: language.value,
      audience: audience.value,
      is_public: false
    })

    if (deck?.id && generatedDeck.value.cards?.length) {
      await addCardsBatch(deck.id, generatedDeck.value.cards)
      navigateTo(`/decks/${deck.id}`)
    }
  } catch (err: any) {
    alert('Ошибка сохранения: ' + err.message)
  } finally {
    isSaving.value = false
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
        Загрузите конспект лекции, методичку или учебник в PDF / DOCX формате. ИИ Gemini извлечет главные термины и создаст карточки.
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
        accept=".pdf,.docx,.doc,.txt" 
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
        <select v-model="mode" class="w-full text-sm rounded-lg border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option value="academic">📚 Академический</option>
          <option value="kids">🧒 Детский (простые слова)</option>
          <option value="language">🌍 Языковой (словарь)</option>
          <option value="test">🧪 Тестовый (Q&A)</option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Язык карточек</label>
        <select v-model="language" class="w-full text-sm rounded-lg border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option value="kk">🇰🇿 Қазақша</option>
          <option value="ru">🇷🇺 Русский</option>
          <option value="en">🇬🇧 English</option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Аудитория</label>
        <select v-model="audience" class="w-full text-sm rounded-lg border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option value="student">Студенты / Взрослые</option>
          <option value="kids">Дети (Kids Mode)</option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Количество карточек</label>
        <select v-model.number="cardCount" class="w-full text-sm rounded-lg border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
          <option :value="5">5 карточек (экспресс)</option>
          <option :value="10">10 карточек (стандарт)</option>
          <option :value="20">20 карточек (полный)</option>
        </select>
      </div>
    </div>

    <div class="flex justify-end">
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

    <!-- PREVIEW GENERATED DECK -->
    <div v-if="generatedDeck" class="space-y-6 pt-6 border-t border-slate-200 dark:border-slate-800">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-2xl font-bold text-slate-900 dark:text-white">{{ generatedDeck.title }}</h2>
          <p class="text-sm text-slate-500">{{ generatedDeck.description }}</p>
        </div>
        <UButton
          size="lg"
          color="emerald"
          :loading="isSaving"
          @click="saveGeneratedDeck"
          class="font-bold"
        >
          💾 {{ $t('create.save_deck') }} ({{ generatedDeck.cards?.length }} карточек)
        </UButton>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div 
          v-for="(c, idx) in generatedDeck.cards" 
          :key="idx"
          class="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2"
        >
          <div class="text-xs font-bold text-indigo-600 dark:text-indigo-400">#{{ idx + 1 }} Вопрос:</div>
          <div class="font-semibold text-slate-900 dark:text-slate-100">{{ c.front }}</div>
          <div class="text-xs font-bold text-emerald-600 dark:text-emerald-400 mt-2">Ответ:</div>
          <div class="text-sm text-slate-700 dark:text-slate-300">{{ c.back }}</div>
          <div v-if="c.hint" class="text-xs text-amber-600 italic">💡 {{ c.hint }}</div>
        </div>
      </div>
    </div>
  </div>
</template>
