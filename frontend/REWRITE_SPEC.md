# Frontend v2 重寫規格書

> 與 `frontend/` 並行開發；上線後逐頁切換流量，舊版作為 fallback。
> 本文件由人工驗收，不設可量測驗收標準。

## 0. 決策摘要

| 項目 | 決定 |
|---|---|
| 目標 | 取代 `frontend/`，作為 Froggy Service 正式前端 |
| UI 還原度 | **不要求 1:1**，借機改 UX；保留品牌色與「呱吉」視覺氣質 |
| 框架 | Vue 3.5 + Vite 8 + TypeScript 6（strict） |
| 狀態 | Pinia 3（Vuex 完全棄用） |
| UI 庫 | **Nuxt UI 4**（Reka UI + Tailwind 4；取代 Element Plus） |
| 路由 | vue-router 5 |
| 樣式 | **Tailwind CSS 4 原生整合**（Nuxt UI 自帶）；design tokens 寫在 CSS 的 `@theme`；少量 scoped SCSS 用於漸層 / 動畫 |
| Auth | 沿用 Firebase Auth + ID Token |
| API client | 由 `drf-yasg` 產出 OpenAPI → openapi-typescript 自動生成 TS 型別 + 手寫薄 client |
| Lint/Format | ESLint flat config + Prettier |
| 測試 | **本輪不導入** Vitest / Playwright |
| 進行方式 | 新目錄 `frontend-v2/` 並行；舊 `frontend/` 不動，作 fallback |
| 上線順序 | About → CaseList → InputDialog → Home |
| 驗收 | 由人工驗收，本 spec 不列可量測標準 |

---

## 1. 目標與非目標

### 目標
- 一份**型別安全、可長期維護**的現代 Vue 3 程式碼基礎。
- API 呼叫一律經過集中的 client；不再在元件裡直接 `axios.get`。
- 狀態邏輯抽成 Pinia store 或 composable；元件只負責呈現與互動。
- 樣式集中：色票、字級、斷點、間距走 design tokens，元件級樣式走 scoped SCSS。
- 借此機會改善：列表頁的搜尋/篩選 UX、案件詳情 dialog、建立案件的多步驟表單、行動裝置版面密度。

### 非目標
- 後端 API 重新設計（只在需要時加端點，例如補 OpenAPI schema 路由）。
- 自寫設計系統（沿用 Nuxt UI 4，不另造輪子）。
- 自動化測試覆蓋（這輪不做）。
- SEO / SSR（仍是 SPA + nginx static）。
- PWA / 離線體驗（沿用現有 vite-plugin-pwa 設定即可，不擴張）。

---

## 2. 技術棧

> 版本對齊 2026-05；所有套件採目前最新 major。**Node ≥ 20.19**（ESLint 10、Firebase 12 都要求 Node 20+）。

```
Vue 3.5.x                   UI 框架
Vite 8.0.x                  Bundler（Rolldown / Oxc，Rust-based；10-30x 比 Vite 5 快）
TypeScript 6.0.x            strict 預設；vue-tsc 3.x 型別檢查
Pinia 3.0.x                 狀態管理（取代 Vuex；僅支援 Vue 3）
vue-router 5.0.x            路由（含 unplugin-vue-router 整合入核心；本輪仍手寫 routes）
@nuxt/ui 4.8.x              UI 元件庫（125+ 元件；Reka UI primitives + Tailwind 4 + Tailwind Variants）
@nuxt/ui/vite               Nuxt UI 的 Vite plugin（auto-import 元件與 composables）
tailwindcss 4.3.x           Utility-first CSS（CSS-first；由 Nuxt UI 內部整合 @tailwindcss/vite）
@vueuse/core 14.x           常用 composables（mediaQuery, storage, debounce…）
axios 1.16.x                HTTP client（沿用，包一層 interceptor）
zod 3.x                     表單 / API 回應 schema 驗證（Nuxt UI UForm 原生支援）
firebase 12.x               Auth ID Token；UI 自寫（firebaseui EOL，不再使用）
sass-embedded 1.x           少量元件級 scoped SCSS（複雜 layout / 動畫用）
unplugin-auto-import 21.x   自動引入 vue / pinia / vue-router API（Nuxt UI 已自帶其元件 auto-import）
ESLint 10 flat config       lint（v10 移除 .eslintrc 舊系統，僅支援 flat config）
Prettier 3.8.x              format
openapi-typescript 7.x      從 Swagger 產 TS 型別
```

### UI 庫選擇：為什麼是 Nuxt UI 而不是 Element Plus
- **與 Tailwind 4 原生整合**：Nuxt UI 本身就是 Tailwind 4 + Tailwind Variants 構建的，無 preflight 與 EP reset 衝突。
- **無障礙第一**：基於 **Reka UI**（Radix-Vue 改名後）的 55+ primitives，自動 ARIA、鍵盤導航、focus management、screen reader 支援。Element Plus 在這塊只是「夠用」。
- **125+ 元件、完全免費**：v4 把原本付費的 Nuxt UI Pro 合併進來，Dashboard / Landing 等高階元件也免費。
- **可在純 Vue 3 + Vite 用**：官方支援 standalone Vue 模式，不需要 Nuxt。
- **取捨**：API 與 Element Plus 不同，工時可能 +20-30%；中文社群範例少於 Element Plus；`el-table` → `UTable`（基於 TanStack Table）能力更強但要重學。
- 本專案允許改 UX，視覺品牌靠 SVG 地圖、漸層背景、商標，不靠 UI 庫風格，故元件 API 重學的邊際成本可接受。

### 升級重點（與 2025 版差異）
- **Vite 8** 用 Rolldown 取代 Rollup/esbuild。我們的 `vite.config.ts` 沒有 `rollupOptions`，純升級無感。CSS minify 預設改用 Lightning CSS。
- **TS 6** 預設 `strict: true`、`types: []`、移除 ES3/ES5 target。本 spec 要求 strict，原本就符合。
- **vue-router 5** 對未用 unplugin-vue-router 的專案**零 breaking change**。
- **Pinia 3** 移除 `defineStore({ id })` 物件式語法，spec 內全部用 `defineStore('id', () => {…})` setup style，符合。
- **ESLint 10** 只認 flat config，spec 本來就規劃 flat config。
- **Firebase 12** 對只用 Auth 的我們無影響。
- **Nuxt UI 4**（2026）NuxtLabs 併入 Vercel 後合併原 Pro 版本、全面開源；底層由 Headless UI 換為 Reka UI。

刻意**不**引入：
- Nuxt（評估後不需要 SSR / 檔案路由；Nuxt UI 可在 Vue + Vite 模式單獨使用）
- Element Plus（已由 Nuxt UI 取代）
- Vitest / Playwright（本輪範圍外）
- Storybook（無 design system 維護需求）
- UnoCSS（與 Tailwind 重疊，二擇一）

---

## 3. 檔案結構

```
frontend-v2/
├── README.md
├── REWRITE_SPEC.md                 # 本檔
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
├── eslint.config.js
├── .prettierrc
├── .env.example                    # VITE_API_BASE, VITE_FIREBASE_*…
├── public/                         # favicon、robots.txt
└── src/
    ├── main.ts                     # app 入口
    ├── App.vue                     # 根元件 + RouterView
    ├── router/
    │   └── index.ts                # 路由表
    ├── stores/                     # Pinia stores（全域狀態）
    │   ├── auth.ts                 # Firebase user / token
    │   ├── meta.ts                 # types / regions / marquees
    │   └── ui.ts                   # isMobile / isInApp / firstVisit
    ├── api/
    │   ├── client.ts               # axios 實例 + interceptor
    │   ├── schema.ts               # 由 openapi-typescript 生成（gitignore 否決定）
    │   ├── cases.ts                # listCases / getCase / createCase
    │   ├── meta.ts                 # listTypes / listRegions / listMarquees
    │   └── insights.ts             # （若需要）儀表板資料
    ├── features/                   # 業務切片：每個 feature 自帶元件 + composable
    │   ├── home/
    │   │   ├── HomePage.vue
    │   │   ├── components/
    │   │   │   ├── SvgMap.vue
    │   │   │   ├── CarouselCards.vue
    │   │   │   └── TextMarquee.vue
    │   │   └── composables/
    │   ├── case-list/
    │   │   ├── CaseListPage.vue
    │   │   ├── components/
    │   │   │   ├── CaseFilters.vue
    │   │   │   ├── CaseTable.vue
    │   │   │   └── CaseDetailDialog.vue
    │   │   └── composables/
    │   │       └── useCaseQuery.ts # 列表查詢狀態 + URL 同步
    │   ├── case-create/
    │   │   ├── CreateCasePage.vue
    │   │   ├── components/
    │   │   │   ├── StepIndicator.vue
    │   │   │   ├── UserInfoForm.vue
    │   │   │   ├── CaseForm.vue
    │   │   │   └── AgreementModal.vue
    │   │   └── composables/
    │   │       └── useCaseDraft.ts
    │   └── about/
    │       ├── AboutPage.vue
    │       └── components/
    ├── shared/                     # 跨 feature 元件 / 工具
    │   ├── components/
    │   │   ├── AppHeader.vue
    │   │   ├── AppFooter.vue
    │   │   ├── BottomDialog.vue
    │   │   ├── ThemeSong.vue
    │   │   └── AuthModal.vue
    │   ├── composables/
    │   │   ├── useAuth.ts
    │   │   ├── useDevice.ts        # isMobile / isInApp / breakpoint
    │   │   └── useAssetUrl.ts
    │   ├── utils/
    │   │   ├── date.ts             # 取代 moment（用 date-fns 或原生 Intl）
    │   │   └── format.ts
    │   └── types/
    │       └── case.ts
    ├── assets/                     # 本地化的字型、圖、音訊
    │   ├── fonts/
    │   ├── images/
    │   └── audio/
    └── styles/
        ├── theme.css               # Tailwind + @nuxt/ui import + @theme tokens + 自訂 utilities
        └── reset.css               # 必要時補強 reset（通常用 Tailwind preflight 即可）
```

說明：
- **`features/`** 切片：一個業務領域一個資料夾。頁面、子元件、composable、樣式收在同一處。
- **`shared/`** 只放跨多個 feature 用到的東西。原則：兩個 feature 用到 → 提升到 shared；只有一個 → 留在 feature 內。
- **`api/`** 是純資料層，**不依賴** Pinia 或 Vue。可被 store / composable / 元件呼叫。
- **`assets/`** 直接放本地素材（取代 GCS 硬編碼，見 §10）。

---

## 4. API 層設計

### 4.1 後端先補一個端點
[backend/config/urls.py](backend/config/urls.py) 目前只掛了 swagger UI（`api/swagger/`），沒有可被工具消費的 JSON。第一步補：

```python
path('api/swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
```

於 frontend-v2 加 npm script：
```json
"gen:api": "openapi-typescript http://localhost:8000/api/swagger.json -o src/api/schema.ts"
```

`schema.ts` 由工具產生，**進版控**（避免 CI / 新人卡關）；變更後重跑 `pnpm gen:api`。

### 4.2 client 結構

`api/client.ts`:
```ts
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE ?? '/api',
  timeout: 15000,
})

apiClient.interceptors.request.use(async (config) => {
  const auth = useAuthStore()
  const token = await auth.getIdToken()
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

apiClient.interceptors.response.use(
  (r) => r,
  (err) => {
    // 401 → 觸發 auth.signOut() + 導向登入
    // 5xx → 顯示通用錯誤 toast
    // 其餘讓呼叫端自己處理
    return Promise.reject(err)
  },
)
```

`api/cases.ts`:
```ts
import type { components } from './schema'
import { apiClient } from './client'

export type Case = components['schemas']['Case']
export type CaseListItem = components['schemas']['VueTableCase']

export async function listCases(params: {…}) { … }
export async function getCase(id: number) { … }
export async function createCase(payload: …) { … }
```

業務元件不直接拿 axios，只用 `api/*` 匯出的函式 + 型別。

### 4.3 錯誤處理慣例
- 預期內錯誤（驗證、找不到）由呼叫端用 try/catch 處理，顯示 inline 訊息。
- 非預期錯誤（5xx、網路）由 interceptor 統一 toast，並回拋讓上層仍可決定要不要中斷流程。
- 不再 `.catch(e => console.log(e))` 吞錯。

---

## 5. 狀態管理（Pinia stores）

對應現有 [frontend/src/store.js](frontend/src/store.js) 拆分：

| Store | 內容 | 來源 |
|---|---|---|
| `auth` | Firebase user、ID token、登入/登出 actions | 原 `state.jwt`, `state.authentication`, `state.header` |
| `meta` | types / regions / marquees（首次載入後快取） | 原 `getTypeList`, `getRegionsList`, `getMarqueeMessages` |
| `ui` | isMobile / isInApp / browser / firstVisit | 原 `setIsMobile`/`setIsInApp`/… |

刻意**不**做的：
- `case` 全域 store——案件列表狀態用 `useCaseQuery` composable（URL query 為事實來源）。
- `isLoadingTable`——loading 是元件 local state，不該是全域。
- `currentTime`、`redirectTo`、`storageDomain`——分別用 composable / router state / env config 取代。

每個 store 用 setup style：
```ts
export const useAuthStore = defineStore('auth', () => {
  const user = ref<FirebaseUser | null>(null)
  const isAuthenticated = computed(() => !!user.value)
  async function getIdToken() { … }
  async function signIn() { … }
  async function signOut() { … }
  return { user, isAuthenticated, getIdToken, signIn, signOut }
})
```

---

## 6. 路由

沿用現有路徑（向後相容外部連結）：

| Path | Name | Component |
|---|---|---|
| `/` → redirect to `/home` | — | — |
| `/home/:success?` | home | `features/home/HomePage.vue` |
| `/cases` | case-list | `features/case-list/CaseListPage.vue` |
| `/create` | case-create | `features/case-create/CreateCasePage.vue` |
| `/about` | about | `features/about/AboutPage.vue` |
| `/:pathMatch(.*)*` | not-found | redirect to home |

新增：
- `meta.requiresAuth`：建立案件需登入；未登入時 router guard 觸發 `AuthModal` 而非導離。
- 路由切換 scroll 行為與舊版相同（top）。

---

## 7. 樣式系統（Nuxt UI 4 + Tailwind 4 原生整合）

### 7.1 整體策略
- **Nuxt UI 元件**處理一切互動 UI：按鈕、輸入框、表單、表格、Modal、Tabs、Steps、Toast…
- **Tailwind utility classes** 處理 layout / spacing / typography / color，直接寫在 template `class=""`。
- **Nuxt UI 的 `ui` prop**：每個 Nuxt UI 元件都接受 `ui` prop（用 Tailwind Variants）做局部覆寫，不需要寫 `:deep()`。
- **design token 單一來源**：寫在 CSS 的 `@theme` 區塊，Nuxt UI 透過 `app.config` 對應到 colors（primary/secondary 等），無需手動同步給其他 UI 庫的 CSS 變數。
- **scoped SCSS** 僅在以下情境使用：
  - 複雜動畫 / keyframes
  - 漸層背景、SVG filter 等 Tailwind 表達不順的場景
  - 跑馬燈 / 輪播 / SVG 地圖等視覺重點

### 7.2 安裝與設定

`vite.config.ts`：
```ts
import vue from '@vitejs/plugin-vue'
import ui from '@nuxt/ui/vite'

export default defineConfig({
  plugins: [
    vue(),
    ui({
      // Nuxt UI 自帶 @tailwindcss/vite，毋須另外安裝
      ui: {
        colors: {
          primary: 'froggy-pink',
          neutral: 'slate',
        },
      },
    }),
  ],
})
```

`src/main.ts`：
```ts
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import ui from '@nuxt/ui/vue-plugin'
import '@/styles/theme.css'
import App from './App.vue'

createApp(App)
  .use(createPinia())
  .use(router)
  .use(ui)   // 註冊 Nuxt UI（auto-import UButton/UInput/…，提供 useToast 等 composable）
  .mount('#app')
```

### 7.3 Design tokens（`src/styles/theme.css`）
Tailwind 4 是 CSS-first，token 直接寫在 CSS 裡。Nuxt UI 會讀取 Tailwind 的色票並對應到自己的語意色（primary/secondary/success/warning/error/info/neutral）：

```css
@import "tailwindcss";
@import "@nuxt/ui";

@theme static {
  /* 品牌色票（froggy 粉紅、藍紫漸層） */
  --color-froggy-pink-50:  #fdf2f5;
  --color-froggy-pink-100: #fce7ed;
  --color-froggy-pink-200: #f9cfdb;
  --color-froggy-pink-300: #f4a5b9;
  --color-froggy-pink-400: #eb7493;
  --color-froggy-pink-500: #dc5f84;
  --color-froggy-pink-600: #BB4577;   /* 主色（沿用舊版 .tagSelected 色） */
  --color-froggy-pink-700: #9a3661;
  --color-froggy-pink-800: #7a2a4c;
  --color-froggy-pink-900: #5c1f39;
  --color-froggy-pink-950: #3a1325;

  /* 字體 */
  --font-display: "Aura", "PingFang TC", "Noto Sans TC", sans-serif;
  --font-sans: "PingFang TC", "Noto Sans TC", sans-serif;

  /* 自訂斷點（Tailwind 預設已含 sm/md/lg/xl/2xl） */
  --breakpoint-xs: 480px;
}

/* 自訂 utility：呱吉專屬漸層背景 */
@utility bg-froggy-gradient {
  background-image: linear-gradient(
    #EFCACD, #DE8F95, #C480A2, #B69FC6, #A2CEE5, #FFFFFF
  );
}
```

使用範例：
```vue
<template>
  <div class="bg-froggy-gradient min-h-screen flex flex-col items-center px-4 py-8">
    <h1 class="text-3xl font-display text-primary-600">案件列表</h1>

    <UInput
      v-model="query"
      placeholder="請輸入編號或內容"
      class="mt-4 w-full max-w-2xl"
      icon="i-lucide-search"
    />

    <UTable :data="cases" :columns="columns" class="mt-6 w-full max-w-5xl" />
  </div>
</template>
```

### 7.4 元件樣式準則
- **預設用 Tailwind utility**。`p-4 flex gap-2 text-sm` 比 `<style>` 區塊更直觀且不需要命名。
- **Nuxt UI 元件的客製**走 `ui` prop（Tailwind Variants），避免 `:deep()`：
  ```vue
  <UButton
    :ui="{ base: 'rounded-full', label: 'font-bold tracking-wider' }"
    label="送出"
  />
  ```
- **單一元件出現超過 3 行樣式時**，考慮抽 component class（用 `@apply`）或 scoped `<style lang="scss">`。
- **不寫色票字面值**（`#BB4577`）。色票用 Tailwind 的 `bg-primary-600` / `text-primary-700`，或 CSS 變數 `var(--color-froggy-pink-600)`。
- **不寫斷點字面值**。用 Tailwind 的 `md:` / `lg:` prefix。
- 全域樣式只有 `theme.css`（Tailwind + Nuxt UI import + tokens）。**不**再有 `style.sass` 大雜燴。

### 7.5 Icon
Nuxt UI 透過 Iconify 載入 icon，慣例為 `i-{collection}-{name}`：
```vue
<UButton icon="i-lucide-search" />
<UIcon name="i-heroicons-x-mark" class="size-5" />
```
本專案預設用 Lucide（現代、簡潔），需要時補裝其他 collection。原 FontAwesome 棄用。

---

## 8. 元件對應計畫

對照 [frontend/src/components/](frontend/src/components/)（14 個）+ [frontend/src/views/](frontend/src/views/)（4 個）：

| 舊元件 | 處置 | 新位置 | 備註 |
|---|---|---|---|
| `views/Home.vue` | 重寫 | `features/home/HomePage.vue` | UX 可改 |
| `views/CaseListPage.vue` | 重寫 | `features/case-list/CaseListPage.vue` | UX 大改：篩選改 sidebar / drawer |
| `views/InputDialogPage.vue` | 重寫 | `features/case-create/CreateCasePage.vue` | 多步驟表單，用 Nuxt UI `UStepper` |
| `views/AboutPage.vue` | 重寫 | `features/about/AboutPage.vue` | 靜態頁，最簡單，首發 |
| `SvgMap.vue` | 保留邏輯、重寫 | `features/home/components/SvgMap.vue` | SVG 內聯，地區點擊事件改 emit |
| `CarouselCards.vue` | 改用 Nuxt UI | `features/home/components/CarouselCards.vue` | 改用 Nuxt UI `UCarousel`（基於 Embla），移除 vue3-carousel |
| `TextMarquee.vue` | 重寫 | `features/home/components/TextMarquee.vue` | CSS-only 跑馬燈，移除 JS 計算 |
| `CaseList.vue` | 拆 3 個 | `case-list/components/{CaseFilters,CaseTable,CaseDetailDialog}.vue` | `UTable`（TanStack Table）+ `UInput` + `UBadge` |
| `CardDetail.vue` | 合併到 dialog | `case-list/components/CaseDetailDialog.vue` | Nuxt UI `UModal` |
| `Dialogue.vue` | 重寫 | `case-create/components/Dialogue.vue` 或直接拆掉 | 看是否仍需要對話氣泡引導 |
| `InputCase.vue` | 重寫 | `case-create/components/CaseForm.vue` | Nuxt UI `UForm` + Zod 驗證 |
| `InputUserInfo.vue` | 重寫 | `case-create/components/UserInfoForm.vue` | 同上 |
| `Workflow.vue` | 重寫 | `case-create/components/StepIndicator.vue` | Nuxt UI `UStepper` |
| `AgreementModal.vue` | 重寫 | `case-create/components/AgreementModal.vue` | Nuxt UI `UModal` 包 markdown |
| `AuthModal.vue` | 重寫 | `shared/components/AuthModal.vue` | `UModal` + 自寫 Firebase Auth UI（不用 firebaseui） |
| `BottomGameDialog.vue` | 評估 | `shared/components/BottomDialog.vue` | 若移除「呱吉對話氣泡」UX，整個拿掉 |
| `ThemeSong.vue` | 保留 | `shared/components/ThemeSong.vue` | 邏輯簡單，補型別 |
| `About.vue`（元件） | 合併到頁面 | — | 內容直接寫進 AboutPage |

---

## 9. 並行運作策略

### 9.1 開發階段
- `frontend-v2/` 與 `frontend/` 在同一 repo。
- `docker-compose.yml` 新增 service `frontend-v2`，dev server 跑在另一個 port（例：8081），proxy 不接它。
- 開發者用 `http://localhost:8081/` 直連 v2 dev server；舊版 `http://localhost/` 維持不變。

### 9.2 上線切流
nginx [proxy/](proxy/) 加路徑分流：
```
/v2/        → frontend-v2 build 出來的靜態檔
/           → frontend 舊版
/api/       → backend（兩者共用）
```
頁面以 `/v2/about`、`/v2/cases`、`/v2/create`、`/v2/home` 逐步開放給內部測試。

驗收每個頁面後，把對應的舊路徑 301 → `/v2/<path>`，舊頁面就退場。
全部頁面切完後：
1. nginx 把 `/v2/` rewrite 到 `/`（或直接拔掉 prefix）。
2. 刪除 `frontend/` 目錄。
3. 更新 [docker-compose.yml](docker-compose.yml) 與 [helm/](helm/) 部署設定。

### 9.3 共用 backend
- v2 用同一個 backend，因此**任何後端契約變更必須向前相容**舊版直到舊版退場。
- 唯一允許的後端改動：補 `api/swagger.json` 路由（無破壞性）。

---

## 10. 靜態資產處理

GCS bucket 已關閉公開存取，且素材 ownership 不明。處置原則：

| 資產 | 處置 |
|---|---|
| `assets/Aura.{woff2,woff,ttf}` | 嘗試從舊機器 / git history 取回；取不到則改 fallback `PingFang TC` / Noto Sans TC，stack 中保留 'Aura' |
| `assets/theme_song.mp3` | 同上；取不到則改可選播放（按鈕亮起但無檔案時隱藏） |
| `images/cases/case-logo.png` | 必須取回或重做（首頁/列表頁/About 都用到） |
| `images/dialog/input/logo.png` | 同上 |
| `images/froggy/*`、`images/about/*`、`images/intro.png`、`images/report_arrow_*.png` | 同上；其中對話氣泡相關若 UX 重設計移除，可整批不取 |

**新規則**：所有素材一律放 `src/assets/`，由 Vite 自動 hashing + bundle，**不再支援外部 ASSET_BASE**。

---

## 11. 重寫順序（建議單頁節奏）

每頁開一個分支、PR、merge 後在 `/v2/...` 上線供內部試用。

1. **基礎建設**（0.5–1 天）
   - 建 `frontend-v2/` 骨架、tsconfig、vite、eslint、prettier、tokens、router 殼、Pinia 殼、API client、`schema.ts` 生成。
   - 後端補 `api/swagger.json` 路由。

2. **AboutPage**（0.5 天）
   - 最簡單，純靜態 + 圖片。當作整套工具鏈的試金石。

3. **CaseListPage**（2 天）
   - 抽 `useCaseQuery`（URL 同步）、`CaseFilters`、`CaseTable`、`CaseDetailDialog`。
   - 借機改 UX：搜尋/篩選可考慮移到 drawer，行動裝置表格改 card list。

4. **CreateCasePage**（2–3 天）
   - 多步驟用 Nuxt UI `UStepper`，每步一個子元件。
   - 表單驗證走 Nuxt UI `UForm` + Zod schema。
   - 加 `useCaseDraft` 把暫存放 localStorage（用 `@vueuse/core` 的 `useLocalStorage`）。
   - `AuthModal` 自寫（Firebase Auth UI 已 EOL），外殼用 `UModal`。

5. **HomePage**（2 天）
   - SVG 地圖、跑馬燈、輪播。視覺最重，留最後做。

6. **退場**（0.5 天）
   - nginx rewrite、刪 `frontend/`、更新 docker / helm / CI。

合計約 **10–13 工作天**（不含等待素材取回的時間；比原估增加 20-30% 反映 Nuxt UI API 學習成本）。

---

## 12. 風險與開放問題

| 風險 | 緩解 |
|---|---|
| Aura 字型 / theme_song / 其他素材取不回 | spec §10 已給 fallback；先把這件事獨立確認 |
| Firebase Auth 舊流程是否仍可用 | 重寫前先用 v2 dev 環境跑一次登入流程確認 token 仍能被 backend 接受 |
| 行動裝置 5 欄表格擁擠（這次破版修復遺留） | v2 改 card list；舊版不再追加 fix |
| 後端 `api/cases/vuetable` 是 vue-tables-2 設計的 legacy 介面 | v2 直接用；長期可考慮加一個更乾淨的 `api/cases/?` 標準分頁端點，但**本輪不做** |
| 「對話氣泡 + 呱吉」UX 是否保留 | 開放問題：保留則 `Dialogue.vue` / `BottomDialog.vue` 要重寫；移除則整套拿掉。**建議於 CreateCasePage 重寫時定案** |
| Nuxt UI API 不熟、踩坑時資源較少 | AboutPage 作為試金石；遇坑時優先查官方文件 ui.nuxt.com 與 GitHub Discussions；必要時 fallback 到自寫元件（Reka UI 仍可直接用） |
| Nuxt UI 對純 Vue 模式（非 Nuxt）的支援度 | 已查證 v4 官方支援；若實作中遇到 Nuxt-only 功能（例：`<NuxtLink>`、`useFetch`），用 vue-router / axios 等效替代 |

---

## 13. 不在本輪內、但建議下一輪做

- Vitest 單元測試（store / composable / 純函式）。
- Playwright E2E（建立案件、列表搜尋兩條 happy path 即可）。
- CI：lint + typecheck + build。
- 視覺迴歸（Percy / Chromatic）。
- i18n（目前繁中硬編碼；若要英文版則用 vue-i18n）。
- 一個乾淨的 `GET /api/cases/` 標準分頁端點，淘汰 `vuetable`。
