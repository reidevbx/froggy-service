<script setup lang="ts">
import { computed } from 'vue'

// CSS-only 跑馬燈：以 keyframes translateX 從右滾到左。
// 取代舊版 TextMarquee（109 行 JS 計算寬度的版本），靠純 CSS 達成同效。

const props = defineProps<{
  messages: string[]
}>()

// 為了無縫循環，把訊息串接兩次：一份原文 + 一份重複，動畫位移 50% 後重置看起來不會跳。
const text = computed(() =>
  props.messages.length ? props.messages.join('　·　') : '',
)
</script>

<template>
  <div
    v-if="text"
    class="relative overflow-hidden bg-white/60 backdrop-blur-sm ring-1 ring-white/60 rounded-full py-2"
  >
    <div class="marquee-track whitespace-nowrap text-sm text-primary-900 font-medium">
      <span class="px-8">{{ text }}</span>
      <span class="px-8">{{ text }}</span>
    </div>
  </div>
</template>

<style scoped>
.marquee-track {
  display: inline-flex;
  animation: marquee 40s linear infinite;
  will-change: transform;
}
@keyframes marquee {
  from { transform: translateX(0); }
  to { transform: translateX(-50%); }
}
</style>
