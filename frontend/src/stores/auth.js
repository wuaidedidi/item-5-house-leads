import { defineStore } from 'pinia'
import { authApi } from '../api'

const tokenKey = 'house_leads_token'
const userKey = 'house_leads_user'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(tokenKey) || '',
    user: JSON.parse(localStorage.getItem(userKey) || 'null'),
    ready: false,
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    role: (state) => state.user?.role || '',
  },
  actions: {
    setAuth(token, user) {
      this.token = token
      this.user = user
      localStorage.setItem(tokenKey, token)
      localStorage.setItem(userKey, JSON.stringify(user))
    },
    setUser(user) {
      this.user = user
      localStorage.setItem(userKey, JSON.stringify(user))
    },
    clearAuth() {
      this.token = ''
      this.user = null
      localStorage.removeItem(tokenKey)
      localStorage.removeItem(userKey)
    },
    async login(payload) {
      const data = await authApi.login(payload)
      this.setAuth(data.accessToken, data.user)
      return data
    },
    async register(payload) {
      return authApi.register(payload)
    },
    async fetchMe() {
      if (!this.token) return null
      const user = await authApi.me()
      this.setUser(user)
      return user
    },
    async updateMe(payload) {
      const user = await authApi.updateMe(payload)
      this.setUser(user)
      return user
    },
    async changePassword(payload) {
      return authApi.changePassword(payload)
    },
  },
})
