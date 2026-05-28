<script setup lang="ts">
import { ref, watch } from 'vue'
import { refDebounced } from '@vueuse/core'
import { storeToRefs } from 'pinia'
import { useMetaStore } from '@/stores/meta'

// 案件列表的篩選列：搜尋框 + 分類 chips + 狀態 chips。
// 元件本身不存狀態，所有變更透過 emit 上拋（v-model 同步 useCaseQuery 的 state）。

const props = defineProps<{
  query: string
  type: number | null
  state: string | null
}>()

const emit = defineEmits<{
  'update:query': [value: string]
  'update:type': [value: number | null]
  'update:state': [value: string | null]
}>()

// 搜尋框 debounce 350ms 才送出，避免每次按鍵都打 API
const inputQuery = ref(props.query)
const debouncedQuery = refDebounced(inputQuery, 350)

watch(debouncedQuery, (v) => {
  if (v !== props.query) emit('update:query', v)
})

// 從外部（如 URL 變動）回灌使用者尚未輸入完的字串
watch(
  () => props.query,
  (v) => {
    if (v !== inputQuery.value) inputQuery.value = v
  },
)

const STATES = [
  { id: 'arranged', text: '處理中', color: 'primary' as const },
  { id: 'disapproved', text: '不受理', color: 'error' as const },
  { id: 'closed', text: '已結案', color: 'success' as const },
]

const meta = useMetaStore()
const { types } = storeToRefs(meta)
void meta.fetchTypes()

function toggleType(id: number) {
  emit('update:type', props.type === id ? null : id)
}

function toggleState(id: string) {
  emit('update:state', props.state === id ? null : id)
}
</script>

<template>
  <div class="space-y-3">
    <!-- 搜尋框 -->
    <UInput
      v-model="inputQuery"
      placeholder="搜尋案件編號或內容"
      icon="i-lucide-search"
      size="lg"
      class="w-full"
      :ui="{ base: 'bg-white/80' }"
    />

    <!-- 分類 chips -->
    <div v-if="types.length" class="flex flex-wrap gap-2 items-center">
      <span class="text-xs font-semibold text-neutral-700 mr-1">分類</span>
      <UButton
        v-for="t in types"
        :key="t.id"
        size="xs"
        :variant="type === t.id ? 'solid' : 'outline'"
        :color="type === t.id ? 'primary' : 'neutral'"
        @click="toggleType(t.id)"
      >
        {{ t.name }}
      </UButton>
      <UButton
        v-if="type !== null"
        size="xs"
        variant="ghost"
        color="neutral"
        icon="i-lucide-x"
        @click="emit('update:type', null)"
      >
        清除
      </UButton>
    </div>

    <!-- 狀態 chips -->
    <div class="flex flex-wrap gap-2 items-center">
      <span class="text-xs font-semibold text-neutral-700 mr-1">狀態</span>
      <UButton
        v-for="s in STATES"
        :key="s.id"
        size="xs"
        :variant="state === s.id ? 'solid' : 'outline'"
        :color="state === s.id ? s.color : 'neutral'"
        @click="toggleState(s.id)"
      >
        {{ s.text }}
      </UButton>
      <UButton
        v-if="state !== null"
        size="xs"
        variant="ghost"
        color="neutral"
        icon="i-lucide-x"
        @click="emit('update:state', null)"
      >
        清除
      </UButton>
    </div>
  </div>
</template>
