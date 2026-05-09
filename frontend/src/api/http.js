import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'
import { useAuthStore } from '../stores/auth'

const recentMessages = new Set()

function showError(message) {
  if (!message) return
  if (recentMessages.has(message)) return
  recentMessages.add(message)
  window.setTimeout(() => recentMessages.delete(message), 2000)
  ElMessage.error({ message, grouping: true, duration: 3200, showClose: true })
}

function getHttpMessage(status) {
  if (status === 401) return '登录已过期，请重新登录'
  if (status === 403) return '当前账号没有操作权限'
  if (status >= 500) return '服务器错误，请稍后重试'
  return '请求失败，请稍后重试'
}

const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

http.interceptors.request.use((config) => {
  const store = useAuthStore()
  if (store.token) {
    config.headers = config.headers || {}
    config.headers.Authorization = `Bearer ${store.token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res && typeof res === 'object' && 'code' in res) {
      if (res.code !== 200) {
        const error = new Error(res.message || '请求失败')
        error._isBusinessError = true
        error.response = response
        showError(res.message || '请求失败')
        if (res.code === 401) {
          const store = useAuthStore()
          store.clearAuth()
          if (router.currentRoute.value.path !== '/login') {
            router.replace({ path: '/login' })
          }
        }
        return Promise.reject(error)
      }
      return res.data
    }
    return res
  },
  (error) => {
    if (error?._isBusinessError) {
      return Promise.reject(error)
    }
    const message = error?.response?.data?.message || getHttpMessage(error?.response?.status) || (error?.request ? '网络错误，请检查网络连接' : '请求失败，请稍后重试')
    showError(message)
    if (error?.response?.status === 401) {
      const store = useAuthStore()
      store.clearAuth()
      if (router.currentRoute.value.path !== '/login') {
        router.replace({ path: '/login' })
      }
    }
    return Promise.reject(error)
  }
)

export { showError }
export default http
