<script setup lang="ts">
import { ref } from 'vue'
import AppShell from '@/shared/components/AppShell.vue'
import CaseFilters from './components/CaseFilters.vue'
import CaseTable from './components/CaseTable.vue'
import CaseDetailDialog from './components/CaseDetailDialog.vue'
import { useCaseQuery } from './composables/useCaseQuery'
import type { CaseListItem } from '@/api/cases'

const {
  state,
  data,
  totalCount,
  loading,
  setQuery,
  setType,
  setState,
  setPage,
  setSort,
} = useCaseQuery()

const selectedCaseId = ref<number | null>(null)

function openDetail(row: CaseListItem) {
  selectedCaseId.value = row.id
}

function closeDetail() {
  selectedCaseId.value = null
}
</script>

<template>
  <AppShell>
    <div class="max-w-5xl mx-auto px-4 py-8 sm:py-12 space-y-6">
      <header class="space-y-1">
        <h1 class="text-3xl sm:text-4xl font-display font-bold text-primary-800">
          案件列表
        </h1>
        <p class="text-sm text-neutral-700">
          所有案件公開呈現，可依分類、狀態、關鍵字篩選。
        </p>
      </header>

      <CaseFilters
        :query="state.query"
        :type="state.type"
        :state="state.state"
        @update:query="setQuery"
        @update:type="setType"
        @update:state="setState"
      />

      <div class="flex items-center justify-between text-xs text-neutral-800 font-medium">
        <span>共 {{ totalCount }} 件</span>
        <span v-if="loading" class="inline-flex items-center gap-1">
          <UIcon name="i-lucide-loader-circle" class="size-3.5 animate-spin" />
          載入中
        </span>
      </div>

      <CaseTable
        :data="data"
        :loading="loading"
        :sort-field="state.sortField"
        :sort-ascending="state.sortAscending"
        @row-click="openDetail"
        @sort-change="setSort"
      />

      <UPagination
        v-if="totalCount > 0"
        :page="state.page"
        :items-per-page="state.perPage"
        :total="totalCount"
        :sibling-count="1"
        class="justify-center"
        @update:page="setPage"
      />

      <CaseDetailDialog :case-id="selectedCaseId" @close="closeDetail" />
    </div>
  </AppShell>
</template>
