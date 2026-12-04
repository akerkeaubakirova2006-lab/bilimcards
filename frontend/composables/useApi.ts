const createUuid = (): string => {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID()
  }
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0
    const v = c === 'x' ? r : (r & 0x3) | 0x8
    return v.toString(16)
  })
}

export const useApi = () => {
  const config = useRuntimeConfig()
  const token = useCookie<string | null>('bilimcards_token', { default: () => null })
  const guestCookie = useCookie<string | null>('bilimcards_guest_id', {
    default: () => null,
    maxAge: 60 * 60 * 24 * 365
  })

  const guestId = useState<string>('bilimcards_guest_id_state', () => {
    if (guestCookie.value) return guestCookie.value
    const id = createUuid()
    guestCookie.value = id
    return id
  })

  if (!guestCookie.value && guestId.value) {
    guestCookie.value = guestId.value
  }

  /**
   * Returns the correct API base URL:
   * - Server-side (SSR inside Docker): http://backend:8000/api/v1
   * - Client-side (browser):           /api/v1 (through Nginx on port 80)
   */
  const getBaseUrl = (): string => {
    if (import.meta.server) {
      return (config.apiBaseInternal as string) || 'http://backend:8000/api/v1'
    }
    const pub = (config.public?.apiBase as string) || '/api/v1'
    if (pub.startsWith('http://backend') || pub.startsWith('http://localhost')) {
      return '/api/v1'
    }
    return pub
  }

  const fetchWithAuth = async <T>(url: string, options: any = {}): Promise<T> => {
    const headers: Record<string, string> = {
      'X-Guest-Id': guestId.value,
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
    guestId,
    getBaseUrl
  }
}
