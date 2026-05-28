<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import type { ConfirmationResult } from 'firebase/auth'
import { useFirebasePhoneAuth } from '@/shared/composables/useFirebaseAuth'
import { useAuthStore } from '@/stores/auth'
import { exchangeFirebaseTokenForJwt } from '@/api/auth'

// 手機認證 modal：
//   step 'phone'  → 輸入手機號碼 + reCAPTCHA → 送 OTP
//   step 'otp'    → 輸入 OTP → Firebase 驗證 → 換 JWT
//   step 'done'   → 成功，呼叫 emit 通知關閉
//
// 取代舊版 firebaseui（已 EOL，不再維護），改用 Firebase Web SDK v12 直接操作。

const props = defineProps<{
  modelValue: boolean
}>()
const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  success: []
}>()

const open = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

type Step = 'phone' | 'otp'
const step = ref<Step>('phone')
const phone = ref('')
const otp = ref('')
const loading = ref(false)
const error = ref('')

const { createRecaptcha, sendCode, reset } = useFirebasePhoneAuth()
let confirmation: ConfirmationResult | null = null

// 開啟時掛上 reCAPTCHA（需等 DOM render 完）
watch(open, async (v) => {
  if (v) {
    step.value = 'phone'
    phone.value = ''
    otp.value = ''
    error.value = ''
    await nextTick()
    try {
      const rc = createRecaptcha('froggy-recaptcha-container')
      await rc.render()
    } catch (e) {
      error.value = '無法載入驗證元件，請稍後再試'
      console.error(e)
    }
  } else {
    reset()
    confirmation = null
  }
})

function toE164(input: string): string {
  // 將「09XXXXXXXX」轉為「+8869XXXXXXXX」；其他輸入則沿用
  const trimmed = input.replace(/\s+/g, '')
  if (/^09\d{8}$/.test(trimmed)) return '+886' + trimmed.slice(1)
  return trimmed
}

async function onSubmitPhone() {
  error.value = ''
  const e164 = toE164(phone.value)
  if (!/^\+886\d{9}$/.test(e164)) {
    error.value = '請輸入正確的台灣手機號碼（09XXXXXXXX）'
    return
  }
  loading.value = true
  try {
    confirmation = await sendCode(e164)
    step.value = 'otp'
  } catch (e) {
    console.error(e)
    error.value = '簡訊發送失敗，請重新整理後再試'
  } finally {
    loading.value = false
  }
}

async function onSubmitOtp() {
  error.value = ''
  if (!/^\d{6}$/.test(otp.value)) {
    error.value = '請輸入 6 位數驗證碼'
    return
  }
  if (!confirmation) {
    error.value = '請先取得驗證碼'
    return
  }
  loading.value = true
  try {
    const cred = await confirmation.confirm(otp.value)
    const idToken = await cred.user.getIdToken()
    const { jwt } = await exchangeFirebaseTokenForJwt(idToken)
    const auth = useAuthStore()
    auth.setUser(cred.user)
    auth.setJwt(jwt)
    emit('success')
    emit('update:modelValue', false)
  } catch (e) {
    console.error(e)
    error.value = '驗證失敗，請確認驗證碼後再試一次'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    title="手機認證"
    description="為了確認您是真實使用者，需要進行一次手機驗證"
  >
    <template #body>
      <div class="space-y-4">
        <UAlert
          v-if="error"
          color="error"
          variant="soft"
          icon="i-lucide-alert-triangle"
          :description="error"
        />

        <div v-if="step === 'phone'" class="space-y-3">
          <UFormField label="手機號碼" required>
            <UInput
              v-model="phone"
              placeholder="09XXXXXXXX"
              icon="i-lucide-phone"
              size="lg"
              class="w-full"
              :disabled="loading"
              @keydown.enter="onSubmitPhone"
            />
          </UFormField>
          <div id="froggy-recaptcha-container" />
          <UButton
            block
            color="primary"
            size="lg"
            :loading="loading"
            @click="onSubmitPhone"
          >
            傳送驗證碼
          </UButton>
        </div>

        <div v-else class="space-y-3">
          <p class="text-sm text-neutral-600">
            驗證碼已發送至 <strong>{{ phone }}</strong>，請查收簡訊。
          </p>
          <UFormField label="6 位數驗證碼" required>
            <UInput
              v-model="otp"
              placeholder="123456"
              icon="i-lucide-key"
              size="lg"
              maxlength="6"
              class="w-full"
              :disabled="loading"
              @keydown.enter="onSubmitOtp"
            />
          </UFormField>
          <UButton
            block
            color="primary"
            size="lg"
            :loading="loading"
            @click="onSubmitOtp"
          >
            完成認證
          </UButton>
          <UButton
            block
            color="neutral"
            variant="ghost"
            size="sm"
            :disabled="loading"
            @click="step = 'phone'"
          >
            重新輸入手機號碼
          </UButton>
        </div>
      </div>
    </template>
  </UModal>
</template>
