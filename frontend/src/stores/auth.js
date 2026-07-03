import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('access_token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const setAuth = (accessToken, userData) => {
    if (!accessToken) {
      console.error('setAuth: accessToken 为空')
      return
    }
    token.value = accessToken
    user.value = userData
    localStorage.setItem('access_token', accessToken)
    localStorage.setItem('user', JSON.stringify(userData))
    console.log('setAuth: token 和用户信息已存储到 localStorage')
  }

  const clearAuth = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  }

  const logout = () => {
    clearAuth()
  }

  return { 
    token, 
    user, 
    setAuth, 
    clearAuth, 
    logout 
  }
})

