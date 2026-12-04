<script setup lang="ts">
const { fetchPublicDecks } = useDeck()

const publicDecks = ref<any[]>([])
const loading = ref(true)
const search = ref('')
const langFilter = ref('')

const loadLibrary = async () => {
  loading.value = true
  try {
    publicDecks.value = await fetchPublicDecks({
      language: langFilter.value || undefined,
      search: search.value.trim() || undefined
    })
  } catch {
    publicDecks.value = []
  } finally {
    loading.value = false
  }
}

onMounted(loadLibrary)
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div class="space-y-1">
        <h1 class="text-3xl font-black text-slate-900 dark:text-white">
          {{ $t('nav.library') }}
        </h1>
        <p class="text-sm text-slate-500">
          Открытые колоды, созданные сообществом учителей и студентов
        </p>
      </div>

      <div class="flex gap-2">
        <UInput v-model="search" placeholder="Поиск колод..." @keyup.enter="loadLibrary" />
        <select v-model="langFilter" @change="loadLibrary" class="text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent py-1.5 px-3">
          <option value="">Все языки</option>
          <option value="kk">🇰🇿 KK</option>
          <option value="ru">🇷🇺 RU</option>
          <option value="en">🇬🇧 EN</option>
        </select>
        <UButton color="primary" @click="loadLibrary">Найти</UButton>
      </div>
    </div>

    <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
      <div v-for="n in 3" :key="n" class="h-44 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 animate-pulse"></div>
    </div>

    <div v-else class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
      <div
        v-for="deck in publicDecks"
        :key="deck.id"
        class="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition flex flex-col justify-between space-y-4"
      >
        <div class="space-y-2">
          <div class="flex items-center justify-between text-xs">
            <span class="font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
              {{ deck.language.toUpperCase() }}
            </span>
            <span class="text-slate-400">📚 {{ deck.card_count }} карт</span>
          </div>

          <h3 class="font-bold text-lg text-slate-900 dark:text-white">{{ deck.title }}</h3>
          <p class="text-xs text-slate-500">{{ deck.description }}</p>
        </div>

        <div class="pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between gap-2">
          <UButton :to="`/decks/${deck.id}`" size="sm" variant="soft" color="gray" class="font-semibold rounded-xl">
            Просмотр
          </UButton>
          <UButton :to="`/study/${deck.id}`" size="sm" color="primary" class="font-bold rounded-xl">
            Изучить 🚀
          </UButton>
        </div>
      </div>
    </div>
  </div>
</template>
