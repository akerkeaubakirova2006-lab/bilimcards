export const useApi = () => {
  const config = useRuntimeConfig()
  const token = useCookie<string | null>('bilimcards_token', { default: () => null })

  /**
   * Returns the correct API base URL:
   * - Server-side (SSR inside Docker): http://backend:8000/api/v1  (Docker internal network)
   * - Client-side (browser):           /api/v1                     (goes through Nginx on port 80)
   */
  const getBaseUrl = (): string => {
    if (process.client) {
      // Browser always uses relative URL → Nginx proxies /api/ to backend
      return '/api/v1'
    }
    // SSR: use internal Docker network URL
    return config.public.apiBase || 'http://backend:8000/api/v1'
  }

  const fetchWithAuth = async <T>(url: string, options: any = {}): Promise<T> => {
    const headers: Record<string, string> = {
      ...(options.headers || {})
    }

    if (token.value) {
      headers['Authorization'] = `Bearer ${token.value}`
    }

    const baseUrl = getBaseUrl()
    const fullUrl = url.startsWith('http') ? url : `${baseUrl}${url}`

    return await $fetch<T>(fullUrl, {
      ...options,
      headers
    })
  }

  return {
    fetchWithAuth,
    token,
    getBaseUrl
  }
}
