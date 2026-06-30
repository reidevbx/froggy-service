<script setup lang="ts">
import { computed } from 'vue'
import { caseContentSchema, type CaseContentSchema } from '../schema'
import type { FormSubmitEvent } from '@nuxt/ui'
import type { CaseDraft } from '../schema'

// 第 3 步：案件內容。
// 檔案上傳本輪暫未實作（舊版透過 /api/files/temp/ 端點，需 JWT，待後續輪次補上）。

const props = defineProps<{
  draft: CaseDraft
  submitting: boolean
}>()

const emit = defineEmits<{
  submit: []
  back: []
}>()

const state = props.draft

const titleCount = computed(() => state.title.length)
const contentCount = computed(() => state.content.length)

async function onSubmit(_event: FormSubmitEvent<CaseContentSchema>) {
  emit('submit')
}
</script>

<template>
  <UForm
    :schema="caseContentSchema"
    :state="state"
    class="space-y-4"
    @submit="onSubmit"
  >
    <UFormField label="案件主旨" name="title" required>
      <template #help>
        <span class="tabular-nums">{{ titleCount }} / 30</span>
      </template>
      <UInput
        v-model="state.title"
        placeholder="一句話描述您要陳情的事"
        size="lg"
        :maxlength="30"
        class="w-full"
      />
    </UFormField>

    <UFormField label="案件內容" name="content" required>
      <template #help>
        <span class="tabular-nums">{{ contentCount }} / 800</span>
      </template>
      <UTextarea
        v-model="state.content"
        placeholder="請詳細描述事件經過、地點、影響、希望的處理方式"
        :rows="8"
        size="lg"
        :maxlength="800"
        class="w-full"
      />
    </UFormField>

    <UFormField label="相關地點（選填）" name="location" help="例：信義路三段、市府轉運站">
      <UInput v-model="state.location" placeholder="例：信義路三段" size="lg" class="w-full" />
    </UFormField>

    <UAlert
      color="neutral"
      variant="soft"
      icon="i-lucide-info"
      title="檔案上傳暫不開放"
      description="本版本暫未開放檔案附件上傳，如需提供照片或文件，請於案件送出後寄信至 servant@65535studio.com 補件。"
    />

    <div class="flex justify-between pt-2">
      <UButton
        variant="ghost"
        color="neutral"
        icon="i-lucide-arrow-left"
        :disabled="submitting"
        @click="emit('back')"
      >
        上一步
      </UButton>
      <UButton
        type="submit"
        color="primary"
        icon="i-lucide-send"
        :loading="submitting"
      >
        送出案件
      </UButton>
    </div>
  </UForm>
</template>
