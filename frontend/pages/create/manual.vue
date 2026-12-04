<script setup lang="ts">
const { createDeck, addCardsBatch } = useDeck()

const title = ref('')
const description = ref('')
const language = ref('ru')
const audience = ref('student')
const cards = ref([
  { front: '', back: '', hint: '' },
  { front: '', back: '', hint: '' }
])
const saving = ref(false)
const errorMsg = ref('')

const addRow = () => {
  cards.value.push({ front: '', back: '', hint: '' })
}

const removeRow = (idx: number) => {
  if (cards.value.length > 1) {
    cards.value.splice(idx, 1)
  }
}

const saveDeck = async () => {
  errorMsg.value = ''
  const validCards = cards.value.filter((c) => c.front.trim() && c.back.trim())
  if (!title.value.trim()) {
    errorMsg.value = 'Введите название колоды'
    return
  }
  if (validCards.length === 0) {
    errorMsg.value = 'Добавьте хотя бы одну заполненную карточку'
    return
  }

  saving.value = true
  try {
    const deck = await createDeck({
      title: title.value.trim(),
      description: description.value.trim() || undefined,
      language: language.value,
      audience: audience.value,
      source_type: 'manual'
    })
    await addCardsBatch(
      deck.id,
      validCards.map((c) => ({
        front: c.front.trim(),
        back: c.back.trim(),
        hint: c.hint.trim() || undefined
      }))
    )
    navigateTo(`/decks/${deck.id}`)
  } catch (err: any) {
    errorMsg.value = err?.data?.detail || err?.message || 'Не удалось сохранить колоду'
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white">Создать колоду вручную</h1>
        <p class="text-sm text-slate-500 mt-1">Заполните название и карточки — колода сразу сохранится в «Мои колоды».</p>
      </div>
      <UButton to="/decks" variant="soft" color="gray">К колодам</UButton>
    </div>

    <div class="bg-white dark:bg-slate-900 p-6 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-4">
      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Название колоды *</label>
        <UInput v-model="title" placeholder="Например: Физика — Законы Ньютона" />
      </div>
      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Описание</label>
        <UInput v-model="description" placeholder="Краткое описание материала" />
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Язык</label>
          <select v-model="language" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
            <option value="kk">🇰🇿 Қазақша</option>
            <option value="ru">🇷🇺 Русский</option>
            <option value="en">🇬🇧 English</option>
          </select>
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Аудитория</label>
          <select v-model="audience" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
            <option value="student">🎓 Студенты / Взрослые</option>
            <option value="kids">🧒 Дети (Kids Mode)</option>
          </select>
        </div>
      </div>
    </div>

    <div class="space-y-3">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-bold text-slate-900 dark:text-white">Карточки ({{ cards.length }})</h2>
        <UButton size="sm" variant="soft" color="indigo" @click="addRow">+ Добавить строку</UButton>
      </div>

      <div
        v-for="(c, idx) in cards"
        :key="idx"
        class="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800 grid grid-cols-1 sm:grid-cols-3 gap-3 items-end"
      >
        <div>
          <label class="block text-xs font-semibold text-slate-500 mb-1">#{{ idx + 1 }} Вопрос / Термин</label>
          <UInput v-model="c.front" placeholder="Термин или вопрос" />
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-500 mb-1">Ответ / Определение</label>
          <UInput v-model="c.back" placeholder="Ответ" />
        </div>
        <div class="flex gap-2 items-end">
          <div class="flex-1">
            <label class="block text-xs font-semibold text-slate-500 mb-1">Подсказка</label>
            <UInput v-model="c.hint" placeholder="Необязательно" />
          </div>
          <UButton v-if="cards.length > 1" size="sm" color="red" variant="soft" @click="removeRow(idx)">✕</UButton>
        </div>
      </div>
    </div>

    <div v-if="errorMsg" class="p-3 rounded-xl bg-red-50 text-red-600 text-sm">{{ errorMsg }}</div>

    <div class="flex justify-end">
      <UButton size="xl" color="emerald" :loading="saving" @click="saveDeck" class="font-bold px-8">
        💾 Сохранить колоду в БД
      </UButton>
    </div>
  </div>
</template>
