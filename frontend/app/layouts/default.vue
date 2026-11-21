<script setup lang="ts">
const { user, isAuthenticated, logout } = useAuth()
</script>

<template>
  <div class="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col">
    <!-- TOP NAVIGATION HEADER -->
    <header class="sticky top-0 z-40 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border-b border-slate-200 dark:border-slate-800">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <NuxtLink to="/" class="flex items-center gap-2.5 font-black text-xl text-indigo-600 dark:text-indigo-400">
          <span class="text-2xl">🎓</span>
          <span>Bilim<span class="text-slate-900 dark:text-white">Cards</span></span>
        </NuxtLink>

        <!-- Center links -->
        <nav class="hidden md:flex items-center gap-1">
          <UButton to="/" variant="ghost" color="gray" class="text-sm font-medium">
            <UIcon name="i-heroicons-home" class="w-4 h-4 mr-1 text-slate-500" />
            {{ $t('nav.dashboard') }}
          </UButton>
          <UButton to="/decks" variant="ghost" color="gray" class="text-sm font-medium">
            <UIcon name="i-heroicons-rectangle-stack" class="w-4 h-4 mr-1 text-slate-500" />
            {{ $t('nav.my_decks') }}
          </UButton>
          <UButton to="/create" variant="ghost" color="gray" class="text-sm font-medium">
            <UIcon name="i-heroicons-plus-circle" class="w-4 h-4 mr-1 text-indigo-500" />
            {{ $t('nav.create') }}
          </UButton>
          <UButton to="/languages/kazakh" variant="ghost" color="gray" class="text-sm font-medium">
            <span class="mr-1">🇰🇿</span>
            {{ $t('nav.kazakh_hub') }}
          </UButton>
          <UButton to="/kids" variant="ghost" color="amber" class="text-sm font-medium">
            <span class="mr-1">🐆</span>
            {{ $t('nav.kids_mode') }}
          </UButton>
          <UButton to="/library" variant="ghost" color="gray" class="text-sm font-medium">
            <UIcon name="i-heroicons-globe-alt" class="w-4 h-4 mr-1 text-slate-500" />
            {{ $t('nav.library') }}
          </UButton>
        </nav>

        <!-- Right: Language & User -->
        <div class="flex items-center gap-3">
          <LanguageSwitcher />

          <template v-if="isAuthenticated">
            <UButton to="/profile" variant="soft" color="indigo" size="sm" class="rounded-full">
              <UIcon name="i-heroicons-user" class="w-4 h-4" />
              <span>{{ user?.username || 'Профиль' }}</span>
            </UButton>
            <UButton @click="logout" variant="ghost" color="gray" size="sm" icon="i-heroicons-arrow-right-on-rectangle" title="Выйти" />
          </template>
          <template v-else>
            <UButton to="/auth/login" variant="ghost" color="gray" size="sm">
              Вход
            </UButton>
            <UButton to="/auth/register" color="primary" size="sm">
              Регистрация
            </UButton>
          </template>
        </div>
      </div>
    </header>

    <!-- MAIN BODY -->
    <main class="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <slot />
    </main>

    <!-- FOOTER -->
    <footer class="border-t border-slate-200 dark:border-slate-800 py-6 text-center text-xs text-slate-500">
      <p>© 2026 BilimCards. Білім — өмір шырағы. Powered by Google Gemini AI & FSRS Spaced Repetition.</p>
    </footer>
  </div>
</template>
