<script setup lang="ts">
import { RouterLink } from 'vue-router'

// 簡潔頂欄：左 brand、右導覽。為了維持背景漸層完整呈現，採半透明 + blur。
</script>

<template>
  <header
    class="sticky top-0 z-20 backdrop-blur-md bg-white/70 border-b border-white/60 shadow-sm"
  >
    <nav class="max-w-5xl mx-auto flex items-center justify-between px-4 py-3">
      <RouterLink
        to="/home"
        class="font-display text-xl font-bold text-primary-700 hover:text-primary-800 transition"
      >
        選服魔鏡號
      </RouterLink>
      <div class="flex items-center gap-1 sm:gap-2">
        <UButton
          to="/home"
          variant="ghost"
          size="sm"
          :ui="{ base: 'text-neutral-800 hover:text-primary-700 hover:bg-white/60 font-medium' }"
        >
          首頁
        </UButton>
        <UButton
          to="/cases"
          variant="ghost"
          size="sm"
          :ui="{ base: 'text-neutral-800 hover:text-primary-700 hover:bg-white/60 font-medium' }"
        >
          案件列表
        </UButton>
        <UButton to="/create" variant="solid" color="primary" size="sm">我需要服務</UButton>
        <UButton
          to="/about"
          variant="ghost"
          size="sm"
          :ui="{ base: 'text-neutral-800 hover:text-primary-700 hover:bg-white/60 font-medium' }"
        >
          關於
        </UButton>
      </div>
    </nav>
  </header>
</template>
