import axios, { type AxiosError } from 'axios'
import { useAuthStore } from '@/stores/auth'

// 集中 HTTP client：
//   - dev 用 Vite proxy 直接打 http://localhost:8000，正式環境由 nginx 處理 /api。
//   - 每個 request 自動帶 Firebase ID Token（Bearer）。
//   - 401 → 清空 user；5xx / network → 暫時只 console.error，UI 層用 try/catch 顯示
//     toast（避免 client 層硬綁 useToast，方便測試）。
export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE ?? '/api',
  timeout: 15000,
})

apiClient.interceptors.request.use(async (config) => {
  const auth = useAuthStore()
  const token = await auth.getIdToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      const auth = useAuthStore()
      auth.setUser(null)
    }
    return Promise.reject(error)
  },
)
