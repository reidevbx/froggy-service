import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listTypes, listRegions, listMarquees } from '@/api/meta'
import type { CaseType, Region, Marquee } from '@/api/meta'

// 元資料快取：types / regions / marquees。
// 各頁面以 fetch* action 觸發載入；重複呼叫不重發請求。
export const useMetaStore = defineStore('meta', () => {
  const types = ref<CaseType[]>([])
  const regions = ref<Region[]>([])
  const marquees = ref<Marquee[]>([])

  const loaded = {
    types: false,
    regions: false,
    marquees: false,
  }

  async function fetchTypes() {
    if (loaded.types) return
    types.value = await listTypes()
    loaded.types = true
  }

  async function fetchRegions() {
    if (loaded.regions) return
    regions.value = await listRegions()
    loaded.regions = true
  }

  async function fetchMarquees() {
    if (loaded.marquees) return
    marquees.value = await listMarquees()
    loaded.marquees = true
  }

  return { types, regions, marquees, fetchTypes, fetchRegions, fetchMarquees }
})
