# 部署指南：Cloudflare Pages（前端）+ Cloud Run（後端）

本專案部署為輕量現代架構：

```
前端 frontend-v2 (Vue 3 SPA)
  └─> Cloudflare Pages（CDN + 自動 HTTPS）
          │ fetch  VITE_API_BASE  →  後端
          ▼
後端 backend (Django + gunicorn)
  └─> Cloud Run（容器、scale-to-zero）
        ├─ Postgres：Neon / Supabase（serverless，TLS 直連）
        ├─ media：GCS bucket（使用者上傳的案件附件）
        └─ static：whitenoise（容器內 serve，免 GCS static bucket）
```

> 前後端分離跨網域，後端以 `django-cors-headers` 放行前端網域；快取用 Django DB cache（無 Redis）。

---

## 前置工具

- `gcloud` CLI（已 `gcloud auth login`、設好 project）
- Docker（build 後端 image）
- `pnpm`（前端 build）；Cloudflare 帳號（Pages）。可選 `npx wrangler`。
- 一個 serverless Postgres（建議 [Neon](https://neon.tech)，免費 tier、免 VPC）

---

## A. 後端 → Cloud Run

### A1. 建立 Postgres（Neon 範例）
1. Neon console 建 project，取得連線資訊（host / db / user / password）。
2. 記下 `POSTGRES_HOST`（形如 `ep-xxx.ap-southeast-1.aws.neon.tech`）。serverless 一律 `POSTGRES_SSLMODE=require`。

### A2. 建立 GCS bucket（media 持久化）
```bash
gcloud storage buckets create gs://<PROJECT>-froggy-media --location=ASIA-EAST1
# case / temp 視需要另開，或共用
```
Cloud Run 的 service account 需有該 bucket 的 `roles/storage.objectAdmin`（A5 會綁定）。

### A3. Build & push image（Artifact Registry）
```bash
gcloud artifacts repositories create froggy --repository-format=docker --location=asia-east1   # 首次
REGION=asia-east1; PROJECT=$(gcloud config get-value project)
IMAGE=$REGION-docker.pkg.dev/$PROJECT/froggy/backend:$(git rev-parse --short HEAD)

gcloud builds submit backend --tag "$IMAGE"
# 或本機：docker build -t "$IMAGE" backend && docker push "$IMAGE"
```

### A4. 一次性 migrate + 建 cache table
啟動腳本（`scripts/gunicorn.sh`）只負責 serve；migrate 與 createcachetable 須先單獨跑一次。
Neon 可直連，最簡單用同一 image 在本機帶 production env 執行：
```bash
docker run --rm --env-file backend/.env.prod "$IMAGE" \
  sh -c "python manage.py migrate && python manage.py createcachetable"
```
（`backend/.env.prod` 依 `backend/.env.example` 填好實際值。）

### A5. 部署 service
```bash
gcloud run deploy froggy-backend \
  --image "$IMAGE" \
  --region "$REGION" \
  --allow-unauthenticated \
  --port 8000 \
  --env-vars-file backend/env.prod.yaml          # 由 backend/.env.example 轉成 yaml；或用多個 --set-env-vars
# 綁定 GCS 權限給 Cloud Run 預設 service account（ADC）
SA=$(gcloud run services describe froggy-backend --region "$REGION" --format 'value(spec.template.spec.serviceAccountName)')
gcloud storage buckets add-iam-policy-binding gs://<PROJECT>-froggy-media \
  --member "serviceAccount:$SA" --role roles/storage.objectAdmin
```
取得後端網址 `https://froggy-backend-xxxx.run.app`，回填 `ALLOWED_HOSTS`、`DOMAIN`，並在 B 步驟設前端 `VITE_API_BASE`。

> Firebase 驗證：Cloud Run service account 需有 Firebase 權限（`roles/firebase.sdkAdminServiceAgent` 或在 Firebase 專案加為成員）；憑證走 ADC，不需掛 JSON。

### A6. 健康檢查
```bash
curl https://froggy-backend-xxxx.run.app/healthz     # → OK
curl https://froggy-backend-xxxx.run.app/api/types   # → 200 JSON
```

---

## B. 前端 → Cloudflare Pages

### B1. 設定
- **Build command**：`pnpm build`
- **Build output directory**：`dist`
- **Root directory**：`frontend-v2`
- **環境變數**（Production & Preview）：
  - `VITE_API_BASE=https://froggy-backend-xxxx.run.app/api`
  - `VITE_FIREBASE_API_KEY=...`
  - `VITE_FIREBASE_AUTH_DOMAIN=...`
  - `VITE_FIREBASE_PROJECT_ID=...`

SPA fallback 由 `frontend-v2/public/_redirects` 提供（已含 `/* /index.html 200`）。

### B2. 部署
**方式一：Git 整合（推薦）**
Cloudflare Dashboard → Pages → 連接 repo → 套用上面 B1 設定 → 每次 push 自動部署。

**方式二：CLI**
```bash
cd frontend-v2
pnpm install && pnpm build
npx wrangler pages deploy dist --project-name froggy
```

### B3. 回填後端 CORS
拿到 Pages 網址（如 `https://froggy.pages.dev`）後，更新後端環境變數並重新部署：
```bash
gcloud run services update froggy-backend --region "$REGION" \
  --update-env-vars CORS_ALLOWED_ORIGINS=https://froggy.pages.dev
```
（自訂網域上線後一併加入。）

---

## C. 串接驗證

1. 開 Pages 網址 → 首頁載入、`/cases` 列表打 API 成功（DevTools Network 無 CORS 錯誤）。
2. 手機驗證登入（Firebase）→ 後端 `/users/token_auth/` 換 JWT。
3. 建立案件（`/create`）→ 上傳附件 → 確認檔案進 GCS media bucket。
4. Django admin（`https://froggy-backend-xxxx.run.app/admin/`）→ 樣式正常（whitenoise serve static）、可管理案件。
