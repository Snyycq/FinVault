import axios from 'axios'
import { useMessage } from 'naive-ui'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export function useApi() {
  const message = useMessage()

  async function get<T>(url: string): Promise<T> {
    const res = await api.get(url)
    return res.data
  }

  async function post<T>(url: string, data?: any): Promise<T> {
    const res = await api.post(url, data)
    return res.data
  }

  async function put<T>(url: string, data?: any): Promise<T> {
    const res = await api.put(url, data)
    return res.data
  }

  async function del(url: string): Promise<void> {
    await api.delete(url)
  }

  return { get, post, put, del }
}
