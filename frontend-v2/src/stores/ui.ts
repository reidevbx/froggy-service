import { defineStore } from 'pinia'
import { computed } from 'vue'
import { useMediaQuery } from '@vueuse/core'

// 簡單 UI 狀態：行動裝置判斷以 media query 為主，比 user-agent 嗅探可靠。
// inApp 判斷仍需偵測 UA（FB / IG 內嵌瀏覽器），於後續補上。
export const useUiStore = defineStore('ui', () => {
  const isMobile = useMediaQuery('(max-width: 480px)')
  const isTablet = useMediaQuery('(max-width: 768px)')
  const isDesktop = computed(() => !isTablet.value)

  return { isMobile, isTablet, isDesktop }
})
