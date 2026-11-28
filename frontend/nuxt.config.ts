// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: true },

  modules: [
    '@nuxt/ui',
    '@nuxt/icon',
    '@pinia/nuxt',
    '@vueuse/nuxt',
    '@nuxtjs/i18n'
  ],

  runtimeConfig: {
    // Server-side only (SSR within Docker uses internal network)
    apiBaseInternal: process.env.NUXT_API_BASE_INTERNAL || 'http://backend:8000/api/v1',
    public: {
      // This is exposed to both server and client
      // Server: http://backend:8000/api/v1 (Docker network)
      // Client: will be overridden in useApi.ts to /api/v1 (relative, through Nginx)
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://backend:8000/api/v1'
    }
  },

  i18n: {
    locales: [
      { code: 'kk', name: 'Қазақша', file: 'kk.json' },
      { code: 'ru', name: 'Русский', file: 'ru.json' },
      { code: 'en', name: 'English', file: 'en.json' }
    ],
    lazy: true,
    langDir: 'i18n',
    defaultLocale: 'ru',
    strategy: 'prefix_except_default'
  },

  colorMode: {
    preference: 'system',
    fallback: 'light'
  },

  app: {
    head: {
      title: 'BilimCards — Обучающее AI-приложение',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Обучающие карточки с интервальным повторением FSRS, Gemini AI и поддержкой казахского и английского языков.' }
      ],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' }
      ]
    }
  }
})
