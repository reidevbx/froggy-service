<script setup lang="ts">
import { computed, h, resolveComponent } from 'vue'
import { useMediaQuery } from '@vueuse/core'
import type { TableColumn, TableRow } from '@nuxt/ui'
import type { CaseListItem } from '@/api/cases'
import { formatShortDate } from '@/shared/utils/date'

// 案件列表呈現：
//   - 桌面（>=md）：Nuxt UI UTable（基於 TanStack Table），可排序
//   - 手機：改用 card list，避免 5 欄硬塞窄螢幕（舊版破版主因）
//
// 排序與資料皆由父層（useCaseQuery）管控，本元件只負責呈現與事件上拋。

const props = defineProps<{
  data: CaseListItem[]
  loading: boolean
  sortField: string
  sortAscending: 'asc' | 'desc'
}>()

const emit = defineEmits<{
  'row-click': [row: CaseListItem]
  'sort-change': [field: string, order: 'asc' | 'desc']
}>()

const isMobile = useMediaQuery('(max-width: 640px)')

const stateColor: Record<string, 'primary' | 'success' | 'error' | 'neutral'> = {
  處理中: 'primary',
  已結案: 'success',
  不受理: 'error',
}

const UBadge = resolveComponent('UBadge')

const columns = computed<TableColumn<CaseListItem>[]>(() => [
  {
    accessorKey: 'id',
    header: '編號',
    cell: ({ row }) => `#${row.original.id}`,
  },
  {
    accessorKey: 'type',
    header: '類型',
  },
  {
    accessorKey: 'create_time',
    header: '時間',
    cell: ({ row }) => formatShortDate(row.original.create_time),
  },
  {
    accessorKey: 'title',
    header: '主旨',
    cell: ({ row }) => row.original.title || '—',
  },
  {
    accessorKey: 'state',
    header: '進度',
    cell: ({ row }) =>
      h(
        UBadge,
        {
          color: stateColor[row.original.state] ?? 'neutral',
          variant: 'subtle',
          size: 'sm',
        },
        () => row.original.state,
      ),
  },
])

// 與 useCaseQuery state 對齊的 sorting model
const sorting = computed({
  get: () => [
    { id: props.sortField, desc: props.sortAscending === 'desc' },
  ],
  set: (val) => {
    const first = val[0]
    if (!first) return
    emit('sort-change', first.id, first.desc ? 'desc' : 'asc')
  },
})
</script>

<template>
  <div>
    <!-- 桌面表格 -->
    <div v-if="!isMobile" class="bg-white/80 backdrop-blur-sm rounded-xl ring-1 ring-white/60 overflow-hidden">
      <UTable
        v-model:sorting="sorting"
        :data="data"
        :columns="columns"
        :loading="loading"
        sticky
        :ui="{
          thead: 'bg-transparent',
          th: 'text-neutral-900 font-bold bg-transparent border-b border-neutral-200',
          td: 'text-neutral-800',
          tr: 'cursor-pointer hover:bg-white/60',
        }"
        @select="(_e: Event, row: TableRow<CaseListItem>) => emit('row-click', row.original)"
      />
    </div>

    <!-- 手機 card list -->
    <ul v-else class="space-y-2">
      <li
        v-for="c in data"
        :key="c.id"
        class="bg-white/80 backdrop-blur-sm rounded-xl ring-1 ring-white/60 p-3 cursor-pointer hover:bg-white/95 transition"
        @click="emit('row-click', c)"
      >
        <div class="flex items-center justify-between gap-2">
          <span class="text-xs text-neutral-500">#{{ c.id }} · {{ c.type }}</span>
          <UBadge
            :color="stateColor[c.state] ?? 'neutral'"
            variant="subtle"
            size="sm"
          >
            {{ c.state }}
          </UBadge>
        </div>
        <p class="mt-1 font-medium text-neutral-900 line-clamp-2">
          {{ c.title || '—' }}
        </p>
        <p class="mt-1 text-xs text-neutral-500">{{ formatShortDate(c.create_time) }}</p>
      </li>
      <li
        v-if="!loading && data.length === 0"
        class="text-center text-sm text-neutral-600 py-8"
      >
        沒有符合條件的案件
      </li>
      <li v-if="loading" class="text-center text-sm text-neutral-600 py-8">載入中…</li>
    </ul>
  </div>
</template>
