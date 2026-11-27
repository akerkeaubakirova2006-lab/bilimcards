<template>
  <div class="max-w-4xl mx-auto space-y-8">
    <div class="text-center space-y-2">
      <h1 class="text-3xl font-black text-slate-900 dark:text-white">
        {{ $t('create.title') }}
      </h1>
      <p class="text-sm text-slate-500">
        Выберите удобный способ создания обучающих материалов
      </p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <NuxtLink 
        to="/create/upload"
        class="bg-white dark:bg-slate-900 p-8 rounded-3xl border-2 border-indigo-200 dark:border-indigo-900/60 hover:border-indigo-500 transition shadow-sm hover:shadow-lg flex flex-col justify-between text-center space-y-4 group"
      >
        <div class="w-16 h-16 rounded-2xl bg-indigo-50 dark:bg-indigo-950/60 mx-auto flex items-center justify-center text-3xl group-hover:scale-110 transition">
          📄
        </div>
        <div>
          <h3 class="text-xl font-bold text-slate-900 dark:text-white">Из PDF / Word</h3>
          <p class="text-xs text-slate-500 mt-2">
            ИИ Gemini прочитает лекцию, конспект или книгу и сам создаст вопросы и ответы.
          </p>
        </div>
        <UButton color="primary" class="w-full font-bold">
          Загрузить документ
        </UButton>
      </NuxtLink>

      <NuxtLink 
        to="/languages/kazakh"
        class="bg-white dark:bg-slate-900 p-8 rounded-3xl border-2 border-emerald-200 dark:border-emerald-900/60 hover:border-emerald-500 transition shadow-sm hover:shadow-lg flex flex-col justify-between text-center space-y-4 group"
      >
        <div class="w-16 h-16 rounded-2xl bg-emerald-50 dark:bg-emerald-950/60 mx-auto flex items-center justify-center text-3xl group-hover:scale-110 transition">
          🇰🇿
        </div>
        <div>
          <h3 class="text-xl font-bold text-slate-900 dark:text-white">Қазақ тілі</h3>
          <p class="text-xs text-slate-500 mt-2">
            Готовые интерактивные словари казахского языка с озвучкой и латиницей.
          </p>
        </div>
        <UButton color="emerald" class="w-full font-bold">
          Открыть словарь
        </UButton>
      </NuxtLink>

      <NuxtLink 
        to="/kids"
        class="bg-white dark:bg-slate-900 p-8 rounded-3xl border-2 border-amber-200 dark:border-amber-900/60 hover:border-amber-500 transition shadow-sm hover:shadow-lg flex flex-col justify-between text-center space-y-4 group"
      >
        <div class="w-16 h-16 rounded-2xl bg-amber-50 dark:bg-amber-950/60 mx-auto flex items-center justify-center text-3xl group-hover:scale-110 transition">
          🐆
        </div>
        <div>
          <h3 class="text-xl font-bold text-slate-900 dark:text-white">Детский режим</h3>
          <p class="text-xs text-slate-500 mt-2">
            Игровой квест по городам Казахстана для детей дошкольного и школьного возраста.
          </p>
        </div>
        <UButton color="amber" class="w-full font-bold">
          Для детей
        </UButton>
      </NuxtLink>
    </div>
  </div>
</template>
