export interface User {
  id: string
  email: string
  username: string
  role: string
  is_kids_mode: boolean
  preferred_language: string
  xp: number
  level: number
}

export const useAuth = () => {
  const { fetchWithAuth, token } = useApi()
  const user = useState<User | null>('auth_user', () => null)
  const isAuthenticated = computed(() => !!token.value)

  const fetchCurrentUser = async () => {
    if (!token.value) return null
    try {
      const data = await fetchWithAuth<User>('/auth/me')
      user.value = data
      return data
    } catch {
      token.value = null
      user.value = null
      return null
    }
  }

  const login = async (username: string, password: string) => {
    const formData = new URLSearchParams()
    formData.append('username', username)
    formData.append('password', password)

    const response = await fetchWithAuth<{ access_token: string; token_type: string }>('/auth/login', {
      method: 'POST',
      body: formData,
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    })

    token.value = response.access_token
    await fetchCurrentUser()
  }

  const register = async (userData: { email: string; username: string; password: string; role?: string; is_kids_mode?: boolean }) => {
    await fetchWithAuth('/auth/register', {
      method: 'POST',
      body: userData
    })
    await login(userData.email, userData.password)
  }

  const logout = () => {
    token.value = null
    user.value = null
    navigateTo('/auth/login')
  }

  return {
    user,
    isAuthenticated,
    login,
    register,
    logout,
    fetchCurrentUser
  }
}
