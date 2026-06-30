import { initializeApp, getApps } from 'firebase/app'
import {
  getAuth,
  onAuthStateChanged,
  RecaptchaVerifier,
  signInWithPhoneNumber,
  signOut,
  type Auth,
  type ConfirmationResult,
} from 'firebase/auth'
import { useAuthStore } from '@/stores/auth'

// Firebase config 從環境變數讀；本機開發時於 .env.local 設定。
// 註：與舊版相同的 Firebase 專案 (froggy-service)，因此線上資料完全相容。
const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
}

let _auth: Auth | null = null

function ensureAuth(): Auth {
  if (_auth) return _auth
  if (!getApps().length) initializeApp(firebaseConfig)
  _auth = getAuth()
  return _auth
}

// 同步 Firebase user 變動到 Pinia auth store（App.vue 啟動時呼叫一次即可）
let _initialized = false
export function initFirebaseAuth() {
  if (_initialized) return
  if (!firebaseConfig.apiKey) {
    // 沒有 API key 時跳過，避免 SDK 報錯（dev 環境未配置時的 graceful fallback）
    return
  }
  const auth = ensureAuth()
  const authStore = useAuthStore()
  onAuthStateChanged(auth, (user) => {
    authStore.setUser(user)
  })
  _initialized = true
}

/**
 * 提供手機認證流程：
 *   1. createRecaptcha(containerId) → 在 container 內掛 reCAPTCHA widget
 *   2. sendCode(e164Phone) → 寄 OTP，回傳 confirmation
 *   3. confirm(otp, confirmation) → 驗證 OTP，成功後 onAuthStateChanged 自動更新 store
 */
export function useFirebasePhoneAuth() {
  let recaptcha: RecaptchaVerifier | null = null

  function createRecaptcha(containerId: string) {
    if (recaptcha) return recaptcha
    const auth = ensureAuth()
    recaptcha = new RecaptchaVerifier(auth, containerId, {
      size: 'normal',
    })
    return recaptcha
  }

  async function sendCode(phoneE164: string): Promise<ConfirmationResult> {
    const auth = ensureAuth()
    if (!recaptcha) throw new Error('reCAPTCHA 尚未初始化')
    return signInWithPhoneNumber(auth, phoneE164, recaptcha)
  }

  function reset() {
    if (recaptcha) {
      try {
        recaptcha.clear()
      } catch {
        /* noop */
      }
      recaptcha = null
    }
  }

  return { createRecaptcha, sendCode, reset }
}

export async function firebaseSignOut() {
  if (!_auth) return
  await signOut(_auth)
}
