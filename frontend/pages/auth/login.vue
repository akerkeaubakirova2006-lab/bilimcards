<script setup lang="ts">
const { login } = useAuth()

const username = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

const handleLogin = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    await login(username.value, password.value)
    navigateTo('/')
  } catch (err: any) {
    errorMessage.value = err.data?.detail || 'Неверный логин или пароль'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="max-w-md mx-auto my-12 bg-white dark:bg-slate-900 p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-xl space-y-6">
    <div class="text-center space-y-2">
      <div class="text-4xl">🎓</div>
      <h1 class="text-2xl font-black text-slate-900 dark:text-white">Вход в BilimCards</h1>
      <p class="text-xs text-slate-500">Войдите, чтобы продолжить обучение и сохранить серию</p>
    </div>

    <div v-if="errorMessage" class="p-3 bg-red-50 dark:bg-red-950/50 border border-red-200 text-red-600 rounded-xl text-xs">
      {{ errorMessage }}
    </div>

    <form @submit.prevent="handleLogin" class="space-y-4">
      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Email или Имя пользователя</label>
        <UInput v-model="username" placeholder="user@example.com" size="lg" required />
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Пароль</label>
        <UInput v-model="password" type="password" placeholder="••••••••" size="lg" required />
      </div>

      <UButton type="submit" block size="xl" color="primary" :loading="loading" class="font-bold">
        Войти
      </UButton>
    </form>

    <div class="text-center text-xs text-slate-500">
      Нет аккаунта? 
      <NuxtLink to="/auth/register" class="text-indigo-600 dark:text-indigo-400 font-bold hover:underline">
        Зарегистрироваться
      </NuxtLink>
    </div>
  </div>
</template>
