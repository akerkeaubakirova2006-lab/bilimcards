<script setup lang="ts">
const { fetchMyDecks, createDeck, deleteDeck } = useDeck()

const decks = ref<any[]>([])
const loading = ref(true)
const loadError = ref(false)
const showCreateModal = ref(false)
const newTitle = ref('')
const newDescription = ref('')
const newLanguage = ref('ru')
const newAudience = ref('student')
const creating = ref(false)

const loadDecks = async () => {
  loading.value = true
  loadError.value = false
  try {
    decks.value = await fetchMyDecks()
  } catch (err) {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

onMounted(loadDecks)

const handleCreateDeck = async () => {
  if (!newTitle.value.trim()) return
  creating.value = true
  try {
    const created = await createDeck({
      title: newTitle.value.trim(),
      description: newDescription.value.trim() || undefined,
      language: newLanguage.value,
      audience: newAudience.value,
      source_type: 'manual'
    })
    showCreateModal.value = false
    newTitle.value = ''
    newDescription.value = ''
    navigateTo(`/decks/${created.id}`)
  } catch (err: any) {
    alert('Ошибка создания колоды: ' + (err?.data?.detail || err?.message))
  } finally {
    creating.value = false
  }
}

const handleDelete = async (id: string, title: string) => {
  if (!confirm(`Удалить колоду «${title}» и все её карточки?`)) return
  try {
    await deleteDeck(id)
    decks.value = decks.value.filter((d) => d.id !== id)
  } catch (err: any) {
    alert('Ошибка удаления: ' + (err?.data?.detail || err?.message))
  }
}
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-6">
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white">
          {{ $t('nav.my_decks') }}
        </h1>
        <p class="text-sm text-slate-500">
          Управляйте вашими обучающими карточками и отслеживайте прогресс
        </p>
      </div>

      <div class="flex flex-wrap gap-2">
        <UButton color="gray" variant="soft" class="font-bold" @click="showCreateModal = true">
          ✏️ Создать вручную
        </UButton>
        <UButton to="/create/upload" color="primary" class="font-bold">
          + Загрузить PDF / Word
        </UButton>
      </div>
    </div>

    <!-- QUICK CREATE INLINE PANEL -->
    <div v-if="showCreateModal" class="bg-white dark:bg-slate-900 rounded-3xl p-6 border-2 border-indigo-200 dark:border-indigo-900 shadow-lg space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-bold text-slate-900 dark:text-white">Новая колода</h2>
        <button @click="showCreateModal = false" class="text-slate-400 hover:text-slate-600 text-sm">✕ Закрыть</button>
      </div>

      <form @submit.prevent="handleCreateDeck" class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div class="sm:col-span-2">
          <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Название колоды *</label>
          <UInput v-model="newTitle" placeholder="Например: История Казахстана — XX век" required />
        </div>
        <div class="sm:col-span-2">
          <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Описание</label>
          <UInput v-model="newDescription" placeholder="Краткое описание темы колоды" />
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Язык</label>
          <select v-model="newLanguage" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
            <option value="kk">🇰🇿 Қазақша</option>
            <option value="ru">🇷🇺 Русский</option>
            <option value="en">🇬🇧 English</option>
          </select>
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Аудитория</label>
          <select v-model="newAudience" class="w-full text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-2 px-3">
            <option value="student">🎓 Студенты / Взрослые</option>
            <option value="kids">🧒 Дети (Kids Mode)</option>
          </select>
        </div>
        <div class="sm:col-span-2 flex justify-end gap-2">
          <UButton variant="ghost" color="gray" @click="showCreateModal = false">Отмена</UButton>
          <UButton type="submit" color="primary" :loading="creating" class="font-bold">Создать и добавить карточки →</UButton>
        </div>
      </form>
    </div>

    <!-- LOADING -->
    <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
      <div v-for="n in 3" :key="n" class="h-48 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 animate-pulse"></div>
    </div>

    <!-- EMPTY -->
    <div v-else-if="loadError" role="alert" class="space-y-3 text-center text-red-600">
      <p>Не удалось загрузить колоды.</p>
      <UButton @click="loadDecks">Повторить</UButton>
    </div>

    <div v-else-if="decks.length === 0" class="bg-white dark:bg-slate-900 rounded-3xl p-12 text-center border border-slate-200 dark:border-slate-800 space-y-4">
      <div class="text-5xl">📚</div>
      <h2 class="text-xl font-bold">У вас пока нет колод</h2>
      <p class="text-sm text-slate-500">Создайте первую колоду вручную или сгенерируйте её из PDF / DOCX конспекта.</p>
      <div class="flex justify-center gap-3">
        <UButton color="primary" to="/create/upload" class="font-bold">Загрузить PDF / DOCX</UButton>
        <UButton color="gray" variant="soft" @click="showCreateModal = true" class="font-bold">Создать вручную</UButton>
      </div>
    </div>

    <!-- DECKS GRID -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
      <div
        v-for="d in decks"
        :key="d.id"
        class="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition flex flex-col justify-between space-y-4"
      >
        <div class="space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span class="text-xs font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400">
              {{ d.language.toUpperCase() }}
            </span>
            <div class="flex items-center gap-2">
              <span class="text-xs text-slate-400 font-medium">
                {{ d.card_count }} карточек
              </span>
              <button
                @click="handleDelete(d.id, d.title)"
                class="text-slate-300 hover:text-red-500 transition text-xs"
                title="Удалить колоду"
              >
                🗑️
              </button>
            </div>
          </div>

          <NuxtLink :to="`/decks/${d.id}`" class="block group">
            <h3 class="font-extrabold text-lg text-slate-900 dark:text-white line-clamp-2 group-hover:text-indigo-600 transition">
              {{ d.title }}
            </h3>
          </NuxtLink>
          <p class="text-xs text-slate-500 line-clamp-2">
            {{ d.description || 'Учебная колода карточек' }}
          </p>
        </div>

        <div class="pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between gap-2">
          <span class="text-xs text-slate-400">
            {{ d.audience === 'kids' ? '🧒 Kids' : '🎓 Студент' }}
          </span>

          <div class="flex gap-2">
            <UButton
              :to="`/decks/${d.id}`"
              size="sm"
              variant="soft"
              color="gray"
              class="font-semibold rounded-xl"
            >
              Карточки
            </UButton>
            <UButton
              :to="`/study/${d.id}`"
              size="sm"
              color="primary"
              class="font-bold rounded-xl"
            >
              Учить 🚀
            </UButton>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
