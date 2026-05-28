<script setup lang="ts">
import AppShell from '@/shared/components/AppShell.vue'

// 基礎建設階段先放 placeholder，HomePage 於重寫順序最後一步實作（§11）。
</script>

<template>
  <AppShell>
    <div class="flex flex-col items-center justify-center text-center px-4 py-24 sm:py-32">
      <h1 class="text-5xl sm:text-6xl font-display font-bold text-primary-800">
        選服魔鏡號
      </h1>
      <p class="mt-4 text-base text-neutral-700">
        台北市議員邱威傑市民服務系統
      </p>
      <div class="mt-10 flex flex-wrap justify-center gap-3">
        <UButton to="/create" color="primary" size="lg" icon="i-lucide-send">
          我需要服務
        </UButton>
        <UButton to="/cases" color="primary" variant="outline" size="lg" icon="i-lucide-list">
          案件列表
        </UButton>
        <UButton to="/about" color="neutral" variant="ghost" size="lg">關於</UButton>
      </div>
      <p class="mt-16 text-xs text-neutral-600">frontend-v2 開發中</p>
    </div>
  </AppShell>
</template>
