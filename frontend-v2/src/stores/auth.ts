import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { User } from 'firebase/auth'

// Pinia 3 setup style。
// Firebase Auth 實際初始化交給 useFirebaseAuth composable（待 case-create 階段補上）。
export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const isAuthenticated = computed(() => user.value !== null)

  function setUser(u: User | null) {
    user.value = u
  }

  async function getIdToken(): Promise<string | null> {
    if (!user.value) return null
    return user.value.getIdToken()
  }

  return { user, isAuthenticated, setUser, getIdToken }
})
