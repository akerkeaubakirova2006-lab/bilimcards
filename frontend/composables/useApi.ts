export const useApi = () => {
  const config = useRuntimeConfig()
  const token = useCookie<string | null>('bilimcards_token', { default: () => null })

  const fetchWithAuth = async <T>(url: string, options: any = {}): Promise<T> => {
    const headers: Record<string, string> = {
      ...(options.headers || {})
    }

    if (token.value) {
      headers['Authorization'] = `Bearer ${token.value}`
    }

    const fullUrl = url.startsWith('http') ? url : `${config.public.apiBase}${url}`

    return await $fetch<T>(fullUrl, {
      ...options,
      headers
    })
  }

  return {
    fetchWithAuth,
    token
  }
}
