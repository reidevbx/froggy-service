<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppShell from '@/shared/components/AppShell.vue'
import TypeSelectStep from './components/TypeSelectStep.vue'
import UserInfoForm from './components/UserInfoForm.vue'
import CaseForm from './components/CaseForm.vue'
import { useCaseDraft } from './composables/useCaseDraft'
import { createCase } from '@/api/cases'

// 三步驟案件建立流程：
//   1. 選擇案件類型
//   2. 個人資料 + 同意條款 + 手機認證
//   3. 案件主旨／內容／地點 → 送出
// 全程 draft 自動寫入 localStorage（useCaseDraft），中途離開可恢復。

const router = useRouter()
const { draft, clear } = useCaseDraft()

const stepIndex = ref(0)
const submitting = ref(false)
const submitError = ref('')
const submitted = ref(false)

const steps = [
  { slot: 'type', title: '選擇類型', icon: 'i-lucide-list' },
  { slot: 'info', title: '您的資料', icon: 'i-lucide-user' },
  { slot: 'case', title: '案件內容', icon: 'i-lucide-file-text' },
] as const

function gotoNext() {
  if (stepIndex.value < steps.length - 1) stepIndex.value += 1
}
function gotoPrev() {
  if (stepIndex.value > 0) stepIndex.value -= 1
}

// 第 1 步：選類別 → 自動進下一步
function onSelectType(id: number) {
  draft.value.type = id
}

async function onSubmit() {
  if (
    draft.value.type == null ||
    draft.value.region == null ||
    !draft.value.username ||
    !draft.value.email ||
    !draft.value.title ||
    !draft.value.content
  ) {
    submitError.value = '請確認所有必填欄位都已填妥'
    return
  }
  submitting.value = true
  submitError.value = ''
  try {
    await createCase({
      uuid: draft.value.uuid,
      type: draft.value.type,
      username: draft.value.username,
      email: draft.value.email,
      address: draft.value.address,
      region: draft.value.region,
      title: draft.value.title,
      content: draft.value.content,
      location: draft.value.location,
    })
    submitted.value = true
    clear()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string }; status?: number } }
    submitError.value =
      err.response?.data?.detail ||
      '送出失敗，請稍後再試或聯絡 02-27297708 分機 7152、7252'
  } finally {
    submitting.value = false
  }
}

function goHome() {
  void router.push({ name: 'home' })
}

const canGotoStep = computed(() => ({
  1: draft.value.type != null,
  2: draft.value.type != null,
}))

function tryGotoStep(idx: number) {
  if (idx < stepIndex.value) {
    stepIndex.value = idx
    return
  }
  if (idx === 1 && canGotoStep.value[1]) stepIndex.value = 1
  if (idx === 2 && canGotoStep.value[2] && stepIndex.value >= 1) stepIndex.value = 2
}
</script>

<template>
  <AppShell>
    <div class="max-w-3xl mx-auto px-4 py-8 sm:py-12 space-y-6">
      <header class="space-y-1">
        <h1 class="text-3xl sm:text-4xl font-display font-bold text-primary-800">
          建立案件
        </h1>
        <p class="text-sm text-neutral-700">
          告訴我們您遇到的問題；我們會在收到後立刻處理，並將去除隱私的內容公開在案件列表。
        </p>
      </header>

      <!-- 成功後的狀態 -->
      <div
        v-if="submitted"
        class="bg-white/80 backdrop-blur-sm ring-1 ring-white/60 rounded-2xl p-8 text-center space-y-4"
      >
        <UIcon name="i-lucide-circle-check" class="size-12 mx-auto text-success-500" />
        <h2 class="text-2xl font-display font-bold text-primary-800">已成功送出！</h2>
        <p class="text-sm text-neutral-700">
          我們已收到您的案件，並將於 E-mail 寄送確認通知，請耐心等候處理。
        </p>
        <div class="flex justify-center gap-3 flex-wrap pt-2">
          <UButton to="/cases" color="primary" icon="i-lucide-list">
            查看案件列表
          </UButton>
          <UButton color="neutral" variant="ghost" @click="goHome">回首頁</UButton>
        </div>
      </div>

      <!-- 表單 -->
      <div v-else class="bg-white/70 backdrop-blur-sm ring-1 ring-white/60 rounded-2xl p-5 sm:p-8 space-y-6">
        <!-- 步驟指示 -->
        <ol class="flex items-center justify-between gap-2">
          <li
            v-for="(s, i) in steps"
            :key="s.slot"
            class="flex-1 flex flex-col items-center text-center cursor-pointer"
            @click="tryGotoStep(i)"
          >
            <div
              class="size-9 rounded-full flex items-center justify-center transition"
              :class="
                i === stepIndex
                  ? 'bg-primary-600 text-white ring-4 ring-primary-200'
                  : i < stepIndex
                    ? 'bg-success-500 text-white'
                    : 'bg-neutral-200 text-neutral-500'
              "
            >
              <UIcon v-if="i < stepIndex" name="i-lucide-check" class="size-5" />
              <UIcon v-else :name="s.icon" class="size-5" />
            </div>
            <span
              class="mt-1 text-xs font-medium"
              :class="i === stepIndex ? 'text-primary-800' : 'text-neutral-600'"
            >
              {{ i + 1 }}. {{ s.title }}
            </span>
          </li>
        </ol>

        <UAlert
          v-if="submitError"
          color="error"
          variant="soft"
          icon="i-lucide-alert-triangle"
          :description="submitError"
        />

        <!-- step content -->
        <TypeSelectStep
          v-if="stepIndex === 0"
          v-model="draft.type"
          @update:model-value="onSelectType"
        />
        <UserInfoForm
          v-else-if="stepIndex === 1"
          :draft="draft"
          @back="gotoPrev"
          @next="gotoNext"
        />
        <CaseForm
          v-else
          :draft="draft"
          :submitting="submitting"
          @back="gotoPrev"
          @submit="onSubmit"
        />

        <div v-if="stepIndex === 0" class="flex justify-end pt-2">
          <UButton
            color="primary"
            trailing-icon="i-lucide-arrow-right"
            :disabled="draft.type == null"
            @click="gotoNext"
          >
            下一步
          </UButton>
        </div>
      </div>
    </div>
  </AppShell>
</template>
