<script setup lang="ts">
const { register } = useAuth()

const username = ref('')
const email = ref('')
const password = ref('')
const role = ref('student')
const isKidsMode = ref(false)
const loading = ref(false)
const errorMessage = ref('')

const handleRegister = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    await register({
      username: username.value,
      email: email.value,
      password: password.value,
      role: role.value,
      is_kids_mode: isKidsMode.value
    })
    navigateTo('/')
  } catch (err: any) {
    errorMessage.value = err.data?.detail || 'Ошибка регистрации'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="max-w-md mx-auto my-12 bg-white dark:bg-slate-900 p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-xl space-y-6">
    <div class="text-center space-y-2">
      <div class="text-4xl">🚀</div>
      <h1 class="text-2xl font-black text-slate-900 dark:text-white">Регистрация в BilimCards</h1>
      <p class="text-xs text-slate-500">Создайте бесплатный аккаунт для умного обучения</p>
    </div>

    <div v-if="errorMessage" class="p-3 bg-red-50 dark:bg-red-950/50 border border-red-200 text-red-600 rounded-xl text-xs">
      {{ errorMessage }}
    </div>

    <form @submit.prevent="handleRegister" class="space-y-4">
      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Имя пользователя</label>
        <UInput v-model="username" placeholder="bolat_2026" size="lg" required />
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Электронная почта</label>
        <UInput v-model="email" type="email" placeholder="bolat@example.com" size="lg" required />
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">Пароль</label>
        <UInput v-model="password" type="password" placeholder="••••••••" size="lg" required />
      </div>

      <div class="pt-2">
        <label class="flex items-center gap-2 cursor-pointer">
          <UCheckbox v-model="isKidsMode" />
          <span class="text-xs font-medium text-slate-700 dark:text-slate-300">
            Включить Детский режим (Kids Mode) 🐆
          </span>
        </label>
      </div>

      <UButton type="submit" block size="xl" color="primary" :loading="loading" class="font-bold">
        Создать аккаунт
      </UButton>
    </form>

    <div class="text-center text-xs text-slate-500">
      Уже есть аккаунт? 
      <NuxtLink to="/auth/login" class="text-indigo-600 dark:text-indigo-400 font-bold hover:underline">
        Войти
      </NuxtLink>
    </div>
  </div>
</template>
