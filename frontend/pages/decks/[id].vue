<script setup lang="ts">
const route = useRoute()
const { getDeck, getDeckCards, addCard, deleteCard } = useDeck()

const deckId = computed(() => route.params.id as string)

const deck = ref<any>(null)
const cards = ref<any[]>([])
const loading = ref(true)
const errorMsg = ref('')

const front = ref('')
const back = ref('')
const hint = ref('')
const example = ref('')
const adding = ref(false)

const loadDeckData = async () => {
  loading.value = true
  errorMsg.value = ''
  try {
    const [d, c] = await Promise.all([
      getDeck(deckId.value),
      getDeckCards(deckId.value)
    ])
    deck.value = d
    cards.value = c
  } catch (err: any) {
    errorMsg.value = err?.data?.detail || err?.message || 'Не удалось загрузить колоду'
  } finally {
    loading.value = false
  }
}

onMounted(loadDeckData)

const handleAddCard = async () => {
  if (!front.value.trim() || !back.value.trim()) return
  adding.value = true
  try {
    const created = await addCard(deckId.value, {
      front: front.value.trim(),
      back: back.value.trim(),
      hint: hint.value.trim() || undefined,
      extra_fields: example.value.trim() ? { example: example.value.trim() } : undefined
    })
    cards.value.push(created)
    if (deck.value) deck.value.card_count = cards.value.length
    front.value = ''
    back.value = ''
    hint.value = ''
    example.value = ''
  } catch (err: any) {
    alert('Ошибка добавления карточки: ' + (err?.data?.detail || err?.message))
  } finally {
    adding.value = false
  }
}

const handleDeleteCard = async (cardId: string) => {
  if (!confirm('Удалить эту карточку?')) return
  try {
    await deleteCard(cardId)
    cards.value = cards.value.filter((c) => c.id !== cardId)
    if (deck.value) deck.value.card_count = cards.value.length
  } catch (err: any) {
    alert('Ошибка удаления: ' + (err?.data?.detail || err?.message))
  }
}
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-8">
    <div class="flex items-center justify-between">
      <NuxtLink to="/decks" class="flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 transition">
        <UIcon name="i-heroicons-arrow-left" class="w-4 h-4" />
        Вернуться к колодам
      </NuxtLink>

      <UButton v-if="deck && cards.length > 0" :to="`/study/${deck.id}`" color="primary" size="lg" class="font-bold">
        🚀 Начать учить ({{ cards.length }})
      </UButton>
    </div>

    <div v-if="loading" class="p-10 text-center text-slate-500">
      Загрузка колоды и карточек...
    </div>

    <div v-else-if="errorMsg" class="p-8 bg-red-50 dark:bg-red-950/30 rounded-3xl text-center text-red-600">
      {{ errorMsg }}
    </div>

    <template v-else-if="deck">
      <!-- DECK HEADER -->
      <div class="bg-white dark:bg-slate-900 p-6 sm:p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
        <div class="flex items-center gap-2 text-xs">
          <span class="font-bold uppercase px-2.5 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
            {{ deck.language.toUpperCase() }}
          </span>
          <span class="px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-500">
            {{ cards.length }} карточек
          </span>
          <span class="px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-500">
            {{ deck.source_type.toUpperCase() }}
          </span>
        </div>
        <h1 class="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white">{{ deck.title }}</h1>
        <p class="text-sm text-slate-500">{{ deck.description }}</p>
      </div>

      <!-- ADD CARD FORM -->
      <div class="bg-white dark:bg-slate-900 p-6 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <h2 class="text-lg font-bold text-slate-900 dark:text-white">+ Добавить карточку в колоду</h2>
        <form @submit.prevent="handleAddCard" class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Вопрос / Термин (Лицевая сторона) *</label>
            <UInput v-model="front" placeholder="Например: Митохондрия" required />
          </div>
          <div>
            <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Ответ / Определение (Обратная сторона) *</label>
            <UInput v-model="back" placeholder="Органелла, синтезирующая АТФ..." required />
          </div>
          <div>
            <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Подсказка (необязательно)</label>
            <UInput v-model="hint" placeholder="Энергетическая станция клетки" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Пример (необязательно)</label>
            <UInput v-model="example" placeholder="В мышечных клетках много митохондрий." />
          </div>
          <div class="sm:col-span-2 flex justify-end">
            <UButton type="submit" color="emerald" :loading="adding" class="font-bold">
              💾 Добавить карточку
            </UButton>
          </div>
        </form>
      </div>

      <!-- CARDS LIST -->
      <div class="space-y-3">
        <h2 class="text-lg font-bold text-slate-900 dark:text-white">
          Карточки колоды ({{ cards.length }})
        </h2>

        <div v-if="cards.length === 0" class="p-8 text-center bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 text-slate-500 text-sm">
          Карточек пока нет. Добавьте первую карточку выше!
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div
            v-for="(c, idx) in cards"
            :key="c.id"
            class="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2 relative"
          >
            <div class="flex items-center justify-between text-xs">
              <span class="font-bold text-indigo-600 dark:text-indigo-400">#{{ idx + 1 }}</span>
              <button @click="handleDeleteCard(c.id)" class="text-slate-300 hover:text-red-500 transition" title="Удалить">
                🗑️
              </button>
            </div>
            <div class="font-bold text-slate-900 dark:text-white">{{ c.front }}</div>
            <div class="text-sm text-slate-600 dark:text-slate-300">{{ c.back }}</div>
            <div v-if="c.hint" class="text-xs text-amber-600 dark:text-amber-400 italic">💡 {{ c.hint }}</div>
            <div v-if="c.extra_fields?.example" class="text-xs text-slate-400 italic">"{{ c.extra_fields.example }}"</div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
