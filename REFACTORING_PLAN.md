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

## 〇、已確認決策（2026-05-28）

- **admin**：拆 django-suit 後改用 **Django 原生 admin**（零維護負擔，視覺美化暫不處理）
- **Django 目標版本**：**4.2 LTS**（逐版 2.2 → 3.2 → 4.2）
- **推進方式**：一路自主推進各階段，每完成里程碑即 commit 並回報，遇決策點再詢問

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

### 階段 2：前端現代化
**目標：Vue 2.5 → Vue 3，Element UI → Element Plus，Node 10 → 20 LTS。**

- [ ] Node 升級 + `node-sass` → `sass`；移除 CDN externals 改正常打包
- [ ] 用 Vue 3 migration build 漸進遷移；`vue-cli` 評估換 Vite
- [ ] Vuex → 評估維持或遷 Pinia
- [ ] Element UI → Element Plus（API 有差異，逐組件改）
- [ ] 周邊套件升級：`axios` 0.18 → 1.x、`vue-router` 3 → 4、移除 `raven`/`vue-raven` 改 `@sentry/vue`

**驗收：** 前端 E2E 測試通過；UI 行為與遷移前一致。

### 階段 3：資源去 GCS 化
- [ ] 取得原始素材（圖片 / 字型 Aura / 主題曲），或替換為可用素材
- [ ] 硬編碼 GCS URL（`store.js:16` 等）改為 repo 內 `public/` 相對路徑或 env 可配置
- [ ] 統一資源載入策略，避免再次綁死外部 bucket

**驗收：** 本機開發圖片/字型正常顯示，無外部 403/CORS 錯誤。

### 階段 4：基礎設施
- [ ] 多架構 Docker image（linux/amd64 + linux/arm64）
- [ ] 更新 Helm chart 對應新 image / 設定
- [ ] 更新 Cloud Build pipeline
- [ ] 移除 `docker-compose.yml` 過時的 `version` 欄位；frontend 不再需 `platform` workaround

**驗收：** CI/CD 全綠；arm64 與 amd64 皆可部署。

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
