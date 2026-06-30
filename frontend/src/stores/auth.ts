import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { User } from 'firebase/auth'
import { useLocalStorage } from '@vueuse/core'

/**
 * 認證狀態：
 *   - user：Firebase user 物件（含 phoneNumber 等）
 *   - jwt：後端發給的 JWT（與舊版相同的 token_auth 流程換來，存 localStorage 跨頁保留）
 *   - phoneNumber：使用者完成認證的手機（顯示用）
 *
 * api/client.ts 的 interceptor 會自動帶 jwt 到 Authorization header。
 */
export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const jwt = useLocalStorage<string | null>('froggy_jwt', null)
  const phoneNumber = useLocalStorage<string | null>('froggy_phone', null)

  const isAuthenticated = computed(() => !!jwt.value)

  function setUser(u: User | null) {
    user.value = u
    if (u?.phoneNumber) phoneNumber.value = u.phoneNumber
  }

  function setJwt(token: string | null) {
    jwt.value = token
  }

  function signOut() {
    jwt.value = null
    phoneNumber.value = null
    user.value = null
  }

  /** 給 api/client.ts interceptor 用：取得當前 JWT。 */
  function getJwt(): string | null {
    return jwt.value
  }

  return { user, jwt, phoneNumber, isAuthenticated, setUser, setJwt, getJwt, signOut }
})
