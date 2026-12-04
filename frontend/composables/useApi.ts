const createUuid = (): string => {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID()
  }
  const bytes = crypto.getRandomValues(new Uint8Array(32))
  let index = 0
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = bytes[index++] & 15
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

  const getBaseUrl = () => import.meta.server ? config.apiBaseInternal : '/api/v1'

  const fetchWithAuth = async <T>(url: string, options: any = {}): Promise<T> => {
    const headers: Record<string, string> = {
      'X-Guest-Id': guestId.value,
      ...(options.headers || {})
    }

    if (token.value) {
      headers['Authorization'] = `Bearer ${token.value}`
    }

    return await $fetch<T>(`${getBaseUrl()}${url}`, {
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
