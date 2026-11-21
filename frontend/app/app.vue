<script setup lang="ts">
const { fetchCurrentUser } = useAuth()

onMounted(async () => {
  await fetchCurrentUser()
})
</script>

<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
  <UNotifications />
</template>
