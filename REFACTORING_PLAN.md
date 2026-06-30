# Froggy Service 重構計畫

> 市民陳情／案件管理系統的現代化遷移計畫
> 制定日期：2026-05-27

## 一、現狀總覽

| 維度 | 現狀 | 風險 |
|------|------|------|
| 後端 | Django 2.2.27 + DRF 3.13，Python 3.8，~3,700 行 / 73 檔 | Django/Python 皆 EOL，有未修補安全漏洞 |
| 前端 | Vue 2.5 + Element UI + Vuex，Node 10，~6,000 行 / 19 組件 | Vue 2 已 EOL，Element UI 停止維護 |
| 資料模型 | 6 apps、~11 模型，核心 `Case` + django-fsm 狀態機 | 邏輯穩定，是產品核心資產 |
| 測試 | 後端 5 檔、前端 0 | **重構安全網不足** |
| 部署 | Docker + Helm/K8s + GCP Cloud Build + GCS | arm64 不支援；資源綁死已關閉的 GCS bucket |

**判斷：這是「現代化遷移」而非「重新設計」。** 業務邏輯不爛，爛的是運行時基座。系統夠小、邊界清楚 → 重構可行性高。

## 〇、已確認決策

### 2026-05-28
- **admin**：拆 django-suit 後改用 **Django 原生 admin**（零維護負擔，視覺美化暫不處理）
- **Django 目標版本**：**4.2 LTS**（逐版 2.2 → 3.2 → 4.2）
- **推進方式**：一路自主推進各階段，每完成里程碑即 commit 並回報，遇決策點再詢問

### 2026-06-30（部署現代化方向轉變）
- **前端策略**：放棄逐組件遷移舊 `frontend/`（Vue 2），改以全新 `frontend-v2/`
  （Vue 3 + Vite + pnpm + Nuxt UI）**取代**；舊 `frontend/` 已刪除。
- **部署架構**：退役 GKE / Helm / Cloud Build / KMS（議員辦公室營運級重裝備，
  個人獨立開發過重）。改為前端 **Cloudflare Pages**、後端 **Cloud Run**。
- **快取**：移除 Redis，改 Django **DB cache**（Cloud Run 無狀態；日後需要再補
  Memorystore / Upstash）。
- **storage**：media 走 GCS（憑證用 ADC）、static 走 whitenoise。
- 部署細節見 `DEPLOY.md`。

## 二、選定策略：原地現代化（方案 A）

保留既有架構與 API 契約，逐層追平依賴斷層。理由：
- 系統規模小（總計 ~1 萬行），領域穩定
- django-fsm 案件狀態機（draft → arranged → closed/disapproved）是經驗證的核心價值，重寫風險高、收益低
- 有現成 API 契約（`/api/swagger/`）可作為前後端解耦的合約

## 三、關鍵升級阻塞點（Blockers）

這些是計畫必須優先處理的「死結」，否則升級會卡住：

| 套件 | 問題 | 替代方案 |
|------|------|----------|
| `django-suit` 全家桶（suit / suit-ckeditor / suit-dashboard / suit-daterange-filter） | 鎖死 Django 2.2，**不支援 Django 3+** | Django 原生 admin + `django-import-export` / `jazzmin` 等現代 admin 主題 |
| `raven==6.10.0` | 舊版 Sentry SDK，已廢棄 | `sentry-sdk`（含 Django integration） |
| `djangorestframework-jwt==1.11.0` | 已棄用、停止維護 | `djangorestframework-simplejwt` |
| `psycopg2-binary==2.8.6` | arm64 無 wheel，需編譯但缺 pg_config | `psycopg[binary]` (psycopg3) |
| `node-sass==4.13.1`（前端） | arm64 無 binary，node-gyp 編譯失敗 | `sass`（dart-sass） |
| Element UI (Vue2) | 停止維護 | Element Plus (Vue3) |
| GCS 硬編碼資源 | bucket 已關閉，圖片/字型全 403 | 資源納入 repo `public/` 或改可配置 env |

## 四、分階段執行計畫

### 階段 0：安全網（最關鍵，先做）
**目標：在改動任何運行時之前，建立可驗證「沒改壞」的測試與基準。**

- [ ] 前端：補核心流程 E2E 測試（提案 → 分派 → 結案），目前前端 0 測試
- [ ] 後端：擴充現有 5 個測試檔，補齊 `Case` 狀態機所有 transition 的測試
- [ ] 凍結 API 契約：從 `/api/swagger/` 匯出 OpenAPI snapshot，作為前後端解耦的回歸基準
- [ ] 修復本機開發環境（arm64）：先讓 `docker-compose up --build` 能跑（見階段 1 前置）

**驗收：** CI 能跑全套測試並通過；OpenAPI snapshot 入庫。

### 階段 1：後端現代化
**目標：Python 3.8 → 3.12，Django 2.2 → 4.2 LTS（再評估 → 5.x）。**

- [x] 先換阻塞依賴：`raven` → `sentry-sdk`（settings/wsgi/logging 改寫，DjangoIntegration 自動掛載）
- [x] `djangorestframework-jwt`（已棄用）→ 移除，JWT 改為自包含實作（pyjwt + Django SECRET_KEY），行為一致
- [ ] `psycopg2` → `psycopg3`：**延後至 Django 升級後**（Django 2.2 不支援 psycopg3，需 3.1+）
- [ ] 拆除 `django-suit` 全家桶，admin 改用原生 + 現代主題
- [ ] 逐版升級 Django：2.2 → 3.2 → 4.2（每跳一版跑全測試 + migration 檢查）
- [ ] 修正棄用 API：`ugettext_lazy` → `gettext_lazy`、`url()` → `path()`、`force_text` 等
- [ ] Dockerfile：base image 改 `python:3.12-slim`，補 `libpq-dev` 讓依賴可編譯
- [ ] 升級 DRF / drf-yasg（或改 `drf-spectacular`）

**驗收：** 後端全測試通過；OpenAPI 契約與階段 0 snapshot 一致；arm64 原生啟動。

### 階段 2：前端現代化（策略轉變 — 改為 frontend-v2 全新重寫取代）

> ⚠️ **2026-06-30 更新**：原「逐組件遷移舊 `frontend/`」策略已放棄。改以全新
> `frontend-v2/`（Vue 3 + Vite + pnpm + Nuxt UI）重寫取代，舊 `frontend/` 已刪除。
> frontend-v2 已完整接上後端 API、可正常 build，並接上 Cloudflare Pages 部署（見階段 4）。
> 以下為原計畫紀錄（已不適用）。

**目標：Vue 2.5 → Vue 3，Element UI → Element Plus，Node 10 → 20 LTS。**

**已完成（建置基礎骨架）：**
- [x] `package.json` 改寫至 Vue 3 生態：vue 3.4、vue-router 4、vuex 4、
  element-plus、axios 1.x、@sentry/vue、vue-gtag、vue3-lazyload、vue3-carousel、
  @fortawesome 6/3、`node-sass` → `sass`（dart-sass）
- [x] build 鏈 `@vue/cli` → **Vite**（`vite.config.js`、根目錄 `index.html`）；
  移除 production CDN externals
- [x] `src/main.js` 改寫為 Vue 3 `createApp` API（plugin 註冊、globalProperties、
  環境變數 `VUE_APP_*` → `VITE_*`）

**待完成（19 個組件逐一遷移，高風險、無測試安全網）：**
- [ ] 逐組件由 Element UI → Element Plus（el-* 元件 API 有差異）
- [ ] `vue-tables-2`（CaseList.vue 的 ServerTable）：依賴 Vue 2 event bus
  `Event.$on/$off`（Vue 3 已移除），需改用替代表格方案或自訂分頁
- [ ] `vue-carousel` → `vue3-carousel`（CarouselCards.vue，API 不同）
- [ ] `vue-uuid` → vue3 用法（InputCase.vue 的 `this.$uuid.v1()`）
- [ ] 各組件的 `$refs`、`v-model`、slot、事件等 Vue 2→3 破壞性語法調整
- [ ] `docker-compose.yml` 前端 image 換成新 Node + 移除 `platform: linux/amd64`
  （dart-sass 解決 arm64 後即可移除）
- [ ] 建前端 E2E/煙霧測試作安全網（目前前端 0 測試）

**驗收：** 前端 E2E 測試通過；UI 行為與遷移前一致。

> ⚠️ **狀態說明**：前端為 19 組件、深度耦合 Vue 2-only API（event bus、Vue.use、
> `$refs` 表格控制）的完整重寫，且無測試安全網。基礎骨架已就緒，但組件層級的
> 遷移與逐一手動驗證工作量大，須分批進行，不宜一次性無驗證地推完。

### 階段 3：資源去 GCS 化
- [ ] 取得原始素材（圖片 / 字型 Aura / 主題曲），或替換為可用素材
- [ ] 硬編碼 GCS URL（`store.js:16` 等）改為 repo 內 `public/` 相對路徑或 env 可配置
- [ ] 統一資源載入策略，避免再次綁死外部 bucket

**驗收：** 本機開發圖片/字型正常顯示，無外部 403/CORS 錯誤。

### 階段 4：部署現代化（✅ 完成 2026-06-30）
退役 GKE / Helm / Cloud Build / KMS，改為輕量無伺服器架構（Cloudflare Pages + Cloud Run）：
- [x] 後端 Cloud Run 化：移除 Redis（→ DB cache）、加 `django-cors-headers`、
  whitenoise serve static、media 走 GCS（ADC）、gunicorn 吃 `$PORT`、
  DB 支援 serverless Postgres（SSL / PORT 可配置）
- [x] 前端 Cloudflare Pages：SPA fallback（`frontend-v2/public/_redirects`）、
  build-time `VITE_API_BASE` 指向 Cloud Run 後端
- [x] 刪除 `helm/`、`nginx/`、`cloudbuild*.yaml`、舊 `frontend/`
- [x] `docker-compose.yml` 精簡為 `backend` / `postgres` / `frontend-v2`（移除 redis / proxy / frontend）
- [x] 部署指南 `DEPLOY.md`

**驗收：** 本機 `docker-compose up` 全綠；部署設定就緒（實際上線步驟見 `DEPLOY.md`）。

## 五、工作量與排序

| 階段 | 預估 | 依賴 |
|------|------|------|
| 0 安全網 | 3-5 天 | 無，**必須先做** |
| 1 後端 | 1-1.5 週 | 階段 0 |
| 2 前端 | 1-1.5 週 | 階段 0（可與階段 1 部分並行） |
| 3 資源 | 2-3 天 | 需團隊提供原始素材 |
| 4 基礎設施 | 2-3 天 | 階段 1、2 |
| **合計** | **約 3-4 週** | — |

## 六、風險與緩解

- **無安全網就動工** → 階段 0 強制先行，禁止跳過
- **django-suit 拆除影響 admin 工作流** → 與辦公室確認 admin 實際使用情境後再選替代主題
- **GCS 素材無法取得** → 提前向團隊確認；取不到則需設計階段準備替代素材
- **Vue 2→3 破壞性變更** → 用官方 migration build 漸進遷移，逐組件驗證
- **逐版升級 Django 的 migration 風險** → 每跳一版跑 `makemigrations --check` 與全測試

## 七、下一步建議

1. 與團隊確認：admin 使用情境、GCS 原始素材是否可取得、目標 Django/Vue 版本上限
2. 啟動階段 0：先補核心案件流程測試作為安全網
3. 待安全網就緒，依序推進階段 1 → 4
