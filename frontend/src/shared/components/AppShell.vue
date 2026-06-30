<script setup lang="ts">
import AppHeader from './AppHeader.vue'
import AppFooter from './AppFooter.vue'

// 共用 shell：粉紅漸層背景 + Header + 主內容區 + Footer。
// 各頁面只需把內容放進 <slot/>，無需自己再寫一次背景與導覽列。
</script>

<template>
  <div class="min-h-screen flex flex-col bg-froggy-gradient">
    <AppHeader />
    <main class="flex-1 w-full">
      <slot />
    </main>
    <AppFooter />
  </div>
</template>
