<script setup lang="ts">
import AppShell from '@/shared/components/AppShell.vue'

// 「關於」頁：政見理念 + 服務原則 + 服務流程 + CTA。
// 舊版的「一週年報告」（Highcharts / SVG 地圖 / 隨機案件）拆出，於 Home 階段補上。

interface Principle {
  icon: string
  title: string
  desc: string
}

const principles: Principle[] = [
  {
    icon: 'i-lucide-eye',
    title: '公開透明',
    desc: '所有案件公開呈現，讓選民服務跟市政質詢一樣可被監督。',
  },
  {
    icon: 'i-lucide-shield-check',
    title: '隱私處理',
    desc: '我們會在收到案件後進行隱私處理，再向全體市民公布內容。',
  },
  {
    icon: 'i-lucide-x-octagon',
    title: '不碰個案利益',
    desc: '只關乎個人利益的、不屬於民代職權的，我們不做。',
  },
  {
    icon: 'i-lucide-map-pin',
    title: '台北市民專屬',
    desc: '只要你生活在台北市，覺得政府該做而沒做好，我們協助處理。',
  },
]

interface FlowStep {
  state: string
  color: 'primary' | 'success' | 'warning' | 'error'
  desc: string
}

const flowSteps: FlowStep[] = [
  {
    state: '可處理',
    color: 'success',
    desc: '我們可以在議會質詢、舉辦會勘，要求市府做出可追蹤的改善回覆。',
  },
  {
    state: '可處理但涉及中央或其他縣市',
    color: 'primary',
    desc: '聯絡相關立委或他縣市議員辦公室協助轉介。',
  },
  {
    state: '不受理',
    color: 'error',
    desc: '與公益無關、或不屬於台北市議員職務範圍的請求，我們會給予「不受理」回覆。',
  },
]
</script>

<template>
  <AppShell>
    <article class="max-w-3xl mx-auto px-4 py-12 sm:py-16 space-y-12 text-neutral-800">
      <!-- Hero / 政見理念 -->
      <section class="space-y-6">
        <div class="space-y-2">
          <p class="text-sm font-semibold tracking-widest text-primary-700 uppercase">
            民主開箱 第一步
          </p>
          <h1
            class="text-4xl sm:text-5xl font-display font-bold text-primary-800 leading-tight"
          >
            公開透明。
          </h1>
        </div>

        <div class="space-y-4 text-base sm:text-lg leading-relaxed">
          <p>口號喊了十幾年，政治仍然跟人心一樣複雜。</p>
          <p>
            密室的會談，檯面下的交換。我們用作秀來度量政治的專業，用喬事的廣度來判斷代議士服務的態度。要杜絕喬罰單與床位這類弊病，<strong class="text-primary-700">選民服務應該要和市政質詢一樣，可以被公開監督</strong>。
          </p>
          <p>
            「選服魔鏡號」是我的政見。只要你生活在台北市，你的意見、你覺得政府該做而沒做好、或是不知道該請誰幫忙的，都可以找我們協助。
          </p>
          <p class="text-primary-800 font-semibold">
            這是「民主開箱」第一步，未來四年，我們繼續前進！
          </p>
        </div>
      </section>

      <!-- 服務原則 -->
      <section>
        <h2 class="text-2xl font-display font-bold text-primary-800 mb-6">服務原則</h2>
        <div class="grid sm:grid-cols-2 gap-4">
          <UCard
            v-for="p in principles"
            :key="p.title"
            :ui="{ root: 'bg-white/70 backdrop-blur-sm ring-1 ring-white/60' }"
          >
            <div class="flex items-start gap-3">
              <UIcon :name="p.icon" class="size-6 text-primary-600 shrink-0 mt-0.5" />
              <div>
                <h3 class="font-bold text-primary-800">{{ p.title }}</h3>
                <p class="mt-1 text-sm text-neutral-700">{{ p.desc }}</p>
              </div>
            </div>
          </UCard>
        </div>
      </section>

      <!-- 案件流程 -->
      <section>
        <h2 class="text-2xl font-display font-bold text-primary-800 mb-3">
          我們怎麼處理你的案件
        </h2>
        <p class="text-sm sm:text-base leading-relaxed mb-6">
          每當收到你的服務需求，我們會立刻發送 E-mail 確認收件並開始處理，先進行隱私處理避免身分被輕易辨識，再依下列三種情形分類：
        </p>
        <ol class="space-y-3">
          <li v-for="(step, i) in flowSteps" :key="step.state" class="flex items-start gap-3">
            <UBadge
              :color="step.color"
              variant="solid"
              size="lg"
              class="shrink-0 mt-0.5 min-w-7 justify-center"
            >
              {{ i + 1 }}
            </UBadge>
            <div>
              <h3 class="font-bold text-primary-800">{{ step.state }}</h3>
              <p class="mt-0.5 text-sm text-neutral-700">{{ step.desc }}</p>
            </div>
          </li>
        </ol>
      </section>

      <!-- CTA -->
      <section
        class="rounded-2xl bg-white/60 backdrop-blur-sm ring-1 ring-white/60 p-6 sm:p-8 text-center space-y-4"
      >
        <h2 class="text-xl sm:text-2xl font-display font-bold text-primary-800">
          有需要幫忙的事情？
        </h2>
        <p class="text-sm text-neutral-700">
          直接在線上提交，我們會儘速回覆。或先看看其他人都在問什麼。
        </p>
        <div class="flex flex-wrap justify-center gap-3">
          <UButton to="/create" color="primary" size="lg" icon="i-lucide-send">
            我需要服務
          </UButton>
          <UButton to="/cases" color="neutral" variant="outline" size="lg" icon="i-lucide-list">
            瀏覽案件列表
          </UButton>
        </div>
      </section>
    </article>
  </AppShell>
</template>
