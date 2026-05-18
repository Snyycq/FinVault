import { createApp } from 'vue'
import { createPinia } from 'pinia'
import naive from 'naive-ui'
import axios from 'axios'
import App from './App.vue'
import router from './router'
import './styles/global.scss'

// Axios interceptors for auth
axios.interceptors.request.use((config) => {
  // 不为登录和注册请求添加 token
  if (config.url?.includes('/api/auth/login') || config.url?.includes('/api/auth/register')) {
    return config
  }
  const token = localStorage.getItem('finvault_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('finvault_token')
      localStorage.removeItem('finvault_user')
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(naive)
app.mount('#app')
