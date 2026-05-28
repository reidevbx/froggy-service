<script setup lang="ts">
import { ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useMetaStore } from '@/stores/meta'
import { useAuthStore } from '@/stores/auth'
import AgreementModal from './AgreementModal.vue'
import AuthModal from '@/shared/components/AuthModal.vue'
import { userInfoSchema, type UserInfoSchema } from '../schema'
import type { FormSubmitEvent } from '@nuxt/ui'
import type { CaseDraft } from '../schema'

// 第 2 步：個人資料 + 手機認證。
// 表單欄位以 v-model 直接寫回父層 draft（局部狀態 → 自動 localStorage 持久化）。
// Zod schema 透過 UForm :schema 串接，UFormField 自動顯示錯誤訊息。

const props = defineProps<{
  draft: CaseDraft
}>()

const emit = defineEmits<{
  next: []
  back: []
}>()

const meta = useMetaStore()
const { regions } = storeToRefs(meta)
void meta.fetchRegions()

const authStore = useAuthStore()
const { isAuthenticated, phoneNumber } = storeToRefs(authStore)

const showAuthModal = ref(false)
const showAgreementModal = ref(false)

const state = props.draft

function onAgreementCheckChange(value: boolean) {
  if (value) {
    // 勾選時自動打開條款讓使用者確認讀過
    showAgreementModal.value = true
    state.agreement = false
  } else {
    state.agreement = false
  }
}

function onAgreementAgree() {
  state.agreement = true
}

async function onSubmit(_event: FormSubmitEvent<UserInfoSchema>) {
  if (!isAuthenticated.value) {
    showAuthModal.value = true
    return
  }
  emit('next')
}
</script>

<template>
  <UForm
    :schema="userInfoSchema"
    :state="state"
    class="space-y-4"
    @submit="onSubmit"
  >
    <UFormField label="您的姓名" name="username" required>
      <UInput v-model="state.username" placeholder="例：邱威傑" size="lg" class="w-full" />
    </UFormField>

    <UFormField label="手機認證" required>
      <div class="flex items-center gap-2 flex-wrap">
        <UBadge
          v-if="isAuthenticated"
          color="success"
          variant="subtle"
          icon="i-lucide-check-circle"
        >
          已認證 {{ phoneNumber }}
        </UBadge>
        <UButton
          v-else
          color="primary"
          variant="outline"
          icon="i-lucide-phone"
          @click="showAuthModal = true"
        >
          進行手機認證
        </UButton>
        <UButton
          v-if="isAuthenticated"
          variant="ghost"
          size="xs"
          color="neutral"
          @click="authStore.signOut()"
        >
          重新認證
        </UButton>
      </div>
      <template #help>
        為確認您是真實使用者，需要進行一次手機驗證；驗證僅做為案件聯絡用途。
      </template>
    </UFormField>

    <UFormField label="身份別（行政區）" name="region" required>
      <USelect
        v-model="state.region"
        :items="regions.map(r => ({ label: r.name, value: r.id }))"
        placeholder="請選擇您居住或關聯的行政區"
        size="lg"
        class="w-full"
      />
    </UFormField>

    <UFormField label="住址（選填）" name="address" help="例：信義路三段">
      <UInput v-model="state.address" placeholder="例：信義路三段" size="lg" class="w-full" />
    </UFormField>

    <UFormField label="Email" name="email" required>
      <UInput
        v-model="state.email"
        type="email"
        placeholder="例：froggy@example.com"
        size="lg"
        class="w-full"
      />
    </UFormField>

    <UFormField name="agreement" required>
      <UCheckbox
        :model-value="state.agreement"
        label="我同意《台北市議員邱威傑市民服務系統使用說明及隱私權政策》"
        @update:model-value="(v: boolean | 'indeterminate') => onAgreementCheckChange(v === true)"
      />
    </UFormField>

    <div class="flex justify-between pt-2">
      <UButton variant="ghost" color="neutral" icon="i-lucide-arrow-left" @click="emit('back')">
        上一步
      </UButton>
      <UButton type="submit" color="primary" trailing-icon="i-lucide-arrow-right">
        下一步
      </UButton>
    </div>

    <AuthModal v-model="showAuthModal" />
    <AgreementModal v-model="showAgreementModal" @agree="onAgreementAgree" />
  </UForm>
</template>
