import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

interface User {
  id: number
  username: string
  is_active: boolean
}

const TOKEN_KEY = 'finvault_token'
const USER_KEY = 'finvault_user'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem(TOKEN_KEY))
  const user = ref<User | null>(null)

  const isLoggedIn = computed(() => !!token.value)

  function setToken(newToken: string) {
    token.value = newToken
    localStorage.setItem(TOKEN_KEY, newToken)
  }

  function setUser(newUser: User) {
    user.value = newUser
    localStorage.setItem(USER_KEY, JSON.stringify(newUser))
  }

  function loadUser() {
    const saved = localStorage.getItem(USER_KEY)
    if (saved) {
      try {
        user.value = JSON.parse(saved)
      } catch {
        user.value = null
      }
    }
  }

  async function login(username: string, password: string) {
    const res = await axios.post('/api/auth/login', { username, password })
    setToken(res.data.access_token)

    // Fetch user info
    const userRes = await axios.get('/api/auth/me', {
      headers: { Authorization: `Bearer ${res.data.access_token}` }
    })
    setUser(userRes.data)
  }

  async function register(username: string, password: string) {
    await axios.post('/api/auth/register', { username, password })
    await login(username, password)
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  // Load user on init
  if (token.value) {
    loadUser()
  }

  return {
    token,
    user,
    isLoggedIn,
    login,
    register,
    logout,
    loadUser,
  }
})
