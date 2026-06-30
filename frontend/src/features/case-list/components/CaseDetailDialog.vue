<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { getCase, type CaseDetail } from '@/api/cases'
import { formatChineseDate } from '@/shared/utils/date'

// 點擊列表 row → 拉取單一案件詳情 → UModal 呈現。
// 內容區包含：標題列／時間／地點／案件內容／處理進度或不受理原因。
//
// 與舊版差異：
//   - 不再用「漸層 banner + 絕對定位標籤」的複雜版面，改為單純標題列
//   - 不受理原因 / 處理進度 用 UAlert / UCard 視覺化
//   - 處理進度卡片用 timeline 風格而非 hr 分隔

const props = defineProps<{
  caseId: number | null
}>()

const emit = defineEmits<{
  close: []
}>()

const open = computed({
  get: () => props.caseId !== null,
  set: (v) => {
    if (!v) emit('close')
  },
})

const detail = ref<CaseDetail | null>(null)
const loading = ref(false)
const error = ref<unknown>(null)

let fetchSeq = 0
async function load(id: number) {
  const seq = ++fetchSeq
  loading.value = true
  error.value = null
  detail.value = null
  try {
    const res = await getCase(id)
    if (seq === fetchSeq) detail.value = res
  } catch (e) {
    if (seq === fetchSeq) error.value = e
  } finally {
    if (seq === fetchSeq) loading.value = false
  }
}

watch(
  () => props.caseId,
  (id) => {
    if (id !== null) void load(id)
    else detail.value = null
  },
  { immediate: true },
)

const stateColor = computed<'primary' | 'success' | 'error' | 'neutral'>(() => {
  switch (detail.value?.state) {
    case '處理中':
      return 'primary'
    case '已結案':
      return 'success'
    case '不受理':
      return 'error'
    default:
      return 'neutral'
  }
})

// 處理進度由新到舊呈現
const arrangesNewestFirst = computed(() =>
  detail.value ? [...detail.value.arranges].reverse() : [],
)
</script>

<template>
  <UModal
    v-model:open="open"
    :ui="{ content: 'max-w-2xl' }"
    :title="detail?.title || (loading ? '案件讀取中⋯' : '案件詳情')"
    :description="detail ? `#${detail.id}  ·  ${detail.type}` : undefined"
  >
    <template #body>
      <div v-if="loading" class="py-8 text-center text-sm text-neutral-600">
        讀取中⋯
      </div>

      <div v-else-if="error" class="py-4">
        <UAlert
          color="error"
          variant="soft"
          icon="i-lucide-alert-triangle"
          title="無法載入案件"
          description="請稍後再試"
        />
      </div>

      <article v-else-if="detail" class="space-y-4 text-sm">
        <!-- 標籤列 -->
        <div class="flex flex-wrap gap-2 items-center">
          <UBadge :color="stateColor" variant="subtle">{{ detail.state }}</UBadge>
          <span class="text-neutral-500">
            {{ formatChineseDate(detail.create_time) }}
          </span>
        </div>

        <!-- 地點 -->
        <div v-if="detail.location" class="flex items-start gap-2 text-neutral-700">
          <UIcon name="i-lucide-map-pin" class="size-4 mt-0.5 shrink-0 text-primary-600" />
          <span>{{ detail.location }}</span>
        </div>

        <!-- 案件內容 -->
        <section>
          <h3 class="font-bold text-neutral-900 mb-1">案件內容</h3>
          <div
            class="whitespace-pre-line leading-relaxed text-neutral-800"
            v-html="detail.content"
          />
        </section>

        <!-- 不受理原因 -->
        <UAlert
          v-if="detail.state === '不受理' && detail.disapprove_info"
          color="error"
          variant="soft"
          icon="i-lucide-info"
          title="案件不受理原因"
          :description="detail.disapprove_info"
        />

        <!-- 處理進度 timeline -->
        <section v-if="detail.state !== '不受理' && arrangesNewestFirst.length">
          <h3 class="font-bold text-neutral-900 mb-2">處理進度</h3>
          <ol class="space-y-3">
            <li
              v-for="(a, i) in arrangesNewestFirst"
              :key="i"
              class="rounded-lg bg-primary-50/60 ring-1 ring-primary-100 p-3"
            >
              <div class="flex items-center justify-between gap-2">
                <h4 class="font-semibold text-primary-800">{{ a.title }}</h4>
                <span class="text-xs text-neutral-500">{{ a.arrange_time }}</span>
              </div>
              <div
                class="mt-1 text-neutral-700 leading-relaxed [&_img]:max-w-full [&_img]:h-auto [&_img]:rounded"
                v-html="a.content"
              />
            </li>
          </ol>
        </section>
      </article>
    </template>
  </UModal>
</template>
