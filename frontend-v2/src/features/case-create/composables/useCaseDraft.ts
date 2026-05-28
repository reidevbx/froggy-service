import { useLocalStorage } from '@vueuse/core'
import { createEmptyDraft, type CaseDraft } from '../schema'

/**
 * 案件建立 draft 暫存：
 *   - 使用者填到一半離開頁面，回來可恢復進度。
 *   - 送出成功後呼叫 clear() 清掉。
 */
const STORAGE_KEY = 'froggy_case_draft_v1'

export function useCaseDraft() {
  const draft = useLocalStorage<CaseDraft>(STORAGE_KEY, createEmptyDraft, {
    mergeDefaults: true,
  })

  function clear() {
    draft.value = createEmptyDraft()
  }

  return { draft, clear }
}
