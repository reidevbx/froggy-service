import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { listCases, type CaseListItem, type ListCasesParams } from '@/api/cases'

/**
 * 案件列表查詢狀態管理。
 *
 * URL query 為唯一事實來源：分頁／搜尋／排序／篩選都同步到 URL，
 * 重新整理頁面或分享連結都能還原相同畫面。
 *
 * 提供的 reactive state 與舊版 vue-tables-2 的介面對齊，
 * 方便逐元件遷移而不必一次性重寫整個查詢邏輯。
 */

export type SortOrder = 'asc' | 'desc'

export interface CaseQueryState {
  query: string
  page: number
  perPage: number
  sortField: string
  sortAscending: SortOrder
  type: number | null
  state: string | null
}

const DEFAULTS: CaseQueryState = {
  query: '',
  page: 1,
  perPage: 10,
  sortField: 'id',
  sortAscending: 'desc',
  type: null,
  state: null,
}

function parseInt10(v: unknown, fallback: number): number {
  const n = Number(v)
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : fallback
}

function parseStateFromRoute(query: Record<string, unknown>): CaseQueryState {
  return {
    query: String(query.q ?? query.keyword ?? '').trim(),
    page: parseInt10(query.page, DEFAULTS.page),
    perPage: parseInt10(query.limit, DEFAULTS.perPage),
    sortField: String(query.sort ?? DEFAULTS.sortField),
    sortAscending: query.ascending === 'asc' ? 'asc' : 'desc',
    type: query.type != null && query.type !== '' ? Number(query.type) : null,
    state: query.state != null && query.state !== '' ? String(query.state) : null,
  }
}

function stateToRouteQuery(s: CaseQueryState): Record<string, string> {
  const out: Record<string, string> = {}
  if (s.query) out.q = s.query
  if (s.page !== DEFAULTS.page) out.page = String(s.page)
  if (s.perPage !== DEFAULTS.perPage) out.limit = String(s.perPage)
  if (s.sortField !== DEFAULTS.sortField) out.sort = s.sortField
  if (s.sortAscending !== DEFAULTS.sortAscending) out.ascending = s.sortAscending
  if (s.type != null) out.type = String(s.type)
  if (s.state != null) out.state = s.state
  return out
}

function toApiParams(s: CaseQueryState): ListCasesParams {
  return {
    limit: s.perPage,
    page: s.page,
    sort: s.sortField,
    ascending: s.sortAscending,
    query: s.query || undefined,
    type: s.type,
    state: s.state,
  }
}

export function useCaseQuery() {
  const route = useRoute()
  const router = useRouter()

  // 從 URL 初始化；後續以 watch(route.query) 雙向同步
  const state = ref<CaseQueryState>(parseStateFromRoute(route.query))

  const data = ref<CaseListItem[]>([])
  const totalCount = ref(0)
  const loading = ref(false)
  const error = ref<unknown>(null)

  const totalPages = computed(() =>
    Math.max(1, Math.ceil(totalCount.value / state.value.perPage)),
  )

  let fetchSeq = 0
  async function fetchCases() {
    const seq = ++fetchSeq
    loading.value = true
    error.value = null
    try {
      const res = await listCases(toApiParams(state.value))
      // 競態保護：只接受最後一次發出的回應
      if (seq !== fetchSeq) return
      data.value = res.data
      totalCount.value = res.count
    } catch (e) {
      if (seq !== fetchSeq) return
      error.value = e
      data.value = []
      totalCount.value = 0
    } finally {
      if (seq === fetchSeq) loading.value = false
    }
  }

  function syncToUrl() {
    void router.replace({ query: stateToRouteQuery(state.value) })
  }

  function setQuery(q: string) {
    state.value.query = q
    state.value.page = 1
    syncToUrl()
  }

  function setType(typeId: number | null) {
    state.value.type = typeId
    state.value.page = 1
    syncToUrl()
  }

  function setState(s: string | null) {
    state.value.state = s
    state.value.page = 1
    syncToUrl()
  }

  function setPage(page: number) {
    state.value.page = page
    syncToUrl()
  }

  function setSort(field: string, order: SortOrder) {
    state.value.sortField = field
    state.value.sortAscending = order
    syncToUrl()
  }

  function reset() {
    state.value = { ...DEFAULTS }
    syncToUrl()
  }

  // URL 變動（含使用者按瀏覽器上下頁）→ 重新抓資料
  watch(
    () => route.query,
    (q) => {
      state.value = parseStateFromRoute(q)
      void fetchCases()
    },
    { immediate: true, deep: true },
  )

  return {
    state,
    data,
    totalCount,
    totalPages,
    loading,
    error,
    setQuery,
    setType,
    setState,
    setPage,
    setSort,
    reset,
    refetch: fetchCases,
  }
}
