<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useToast } from '@nuxt/ui/runtime/composables/useToast.js'
import AppShell from '@/shared/components/AppShell.vue'
import Marquee from './components/Marquee.vue'
import { useMetaStore } from '@/stores/meta'

// 首頁：Hero（標題 / slogan / CTA）+ 跑馬燈通知 + 三大快捷入口 + 政見摘要區。
// 舊版的「Dialogue + SvgMap + Highcharts 一週年報告 + CarouselCards」屬於重型視覺，
// 本輪重寫以清晰、可量產為優先，動畫戲法暫不重做（保留為下一輪可選工作）。

const route = useRoute()
const meta = useMetaStore()
const { marquees } = storeToRefs(meta)
void meta.fetchMarquees()

const marqueeTexts = computed(() => marquees.value.filter((m) => m.display).map((m) => m.message))

// 透過 /home/:success? 路由攜帶送出成功旗標，提示 Toast 後清除
const submittedSuccess = computed(() => route.params.success === 'true')

const features = [
  {
    title: '我需要服務',
    desc: '線上提出陳情、政策建議、或請求協助',
    to: '/create',
    icon: 'i-lucide-megaphone',
    color: 'primary' as const,
  },
  {
    title: '案件列表',
    desc: '瀏覽所有公開的市民陳情案件',
    to: '/cases',
    icon: 'i-lucide-list',
    color: 'neutral' as const,
  },
  {
    title: '關於魔鏡號',
    desc: '我們的服務理念與處理流程',
    to: '/about',
    icon: 'i-lucide-info',
    color: 'neutral' as const,
  },
]

const toast = useToast()
onMounted(() => {
  if (submittedSuccess.value) {
    toast.add({
      title: '案件已成功送出',
      description: '我們已收到您的案件，謝謝！',
      icon: 'i-lucide-circle-check',
      color: 'success',
    })
  }
})
</script>

<template>
  <AppShell>
    <div class="max-w-5xl mx-auto px-4 py-10 sm:py-16 space-y-12">
      <!-- Hero -->
      <section class="text-center space-y-5">
        <p class="text-sm font-semibold tracking-widest text-primary-700 uppercase">
          台北市議員邱威傑 · 市民服務系統
        </p>
        <h1 class="text-5xl sm:text-7xl font-display font-bold text-primary-800 leading-tight">
          選服魔鏡號
        </h1>
        <p class="max-w-xl mx-auto text-base sm:text-lg text-neutral-700 leading-relaxed">
          將「選民服務」公開上網，
          <strong class="text-primary-700">案件公開、處理透明、可被監督</strong>。
        </p>
        <div class="flex flex-wrap justify-center gap-3 pt-2">
          <UButton to="/create" color="primary" size="lg" icon="i-lucide-send">
            我需要服務
          </UButton>
          <UButton
            to="/cases"
            size="lg"
            icon="i-lucide-list"
            :ui="{ base: 'bg-white/90 hover:bg-white text-primary-700 hover:text-primary-800 ring-1 ring-white/80 hover:ring-primary-200 shadow-sm' }"
          >
            看看其他人在問什麼
          </UButton>
        </div>
      </section>

      <!-- 跑馬燈 -->
      <Marquee :messages="marqueeTexts" />

      <!-- 快捷入口 -->
      <section class="grid sm:grid-cols-3 gap-4">
        <RouterLink
          v-for="f in features"
          :key="f.to"
          :to="f.to"
          class="group bg-white/70 backdrop-blur-sm ring-1 ring-white/60 rounded-2xl p-6 hover:bg-white/90 hover:ring-primary-300 transition"
        >
          <UIcon
            :name="f.icon"
            class="size-9 text-primary-600 group-hover:text-primary-700 transition"
          />
          <h3 class="mt-3 text-xl font-display font-bold text-primary-800">
            {{ f.title }}
          </h3>
          <p class="mt-1 text-sm text-neutral-700">{{ f.desc }}</p>
          <span
            class="mt-3 inline-flex items-center gap-1 text-sm font-medium text-primary-700 group-hover:gap-2 transition-all"
          >
            前往
            <UIcon name="i-lucide-arrow-right" class="size-4" />
          </span>
        </RouterLink>
      </section>

      <!-- 政見摘要 -->
      <section class="bg-white/60 backdrop-blur-sm ring-1 ring-white/60 rounded-2xl p-6 sm:p-10">
        <div class="grid sm:grid-cols-2 gap-6 items-start">
          <div class="space-y-3">
            <h2 class="text-2xl sm:text-3xl font-display font-bold text-primary-800">
              民主開箱 · 第一步
            </h2>
            <p class="text-sm sm:text-base leading-relaxed text-neutral-700">
              我們相信，<strong class="text-primary-700">選民服務應該要和市政質詢一樣，可以被公開監督</strong>。
              收到案件後，我們會進行隱私處理，再向全體市民公開：
              一個市議員，到底做了什麼、又應該做些什麼？
            </p>
            <UButton
              to="/about"
              variant="link"
              color="primary"
              trailing-icon="i-lucide-arrow-right"
              class="-mx-3"
            >
              了解更多
            </UButton>
          </div>
          <ul class="space-y-3 text-sm text-neutral-800 [&_strong]:text-primary-800 [&_strong]:font-bold">
            <li class="flex items-start gap-2">
              <UIcon name="i-lucide-eye" class="size-5 text-primary-700 shrink-0 mt-0.5" />
              <span><strong>公開透明</strong>：所有案件去除隱私後公開呈現</span>
            </li>
            <li class="flex items-start gap-2">
              <UIcon name="i-lucide-shield-check" class="size-5 text-primary-700 shrink-0 mt-0.5" />
              <span><strong>隱私處理</strong>：個資不會與第三方共享</span>
            </li>
            <li class="flex items-start gap-2">
              <UIcon name="i-lucide-clock" class="size-5 text-primary-700 shrink-0 mt-0.5" />
              <span><strong>追蹤回覆</strong>：每件案件均有處理進度紀錄</span>
            </li>
            <li class="flex items-start gap-2">
              <UIcon name="i-lucide-map-pin" class="size-5 text-primary-700 shrink-0 mt-0.5" />
              <span><strong>台北市民專屬</strong>：與台北市政相關的服務需求</span>
            </li>
          </ul>
        </div>
      </section>
    </div>
  </AppShell>
</template>
