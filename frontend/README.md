# Froggy Service Frontend v2

> 取代 `frontend/` 的新世代前端。重寫規劃見 [REWRITE_SPEC.md](./REWRITE_SPEC.md)。

## 技術棧

Vue 3.5 · Vite 8 · TypeScript 6（strict）· Pinia 3 · vue-router 5 · Nuxt UI 4 · Tailwind CSS 4 · ESLint 10 flat · Prettier · Firebase Auth · Zod

需要 **Node ≥ 20.19** 與 **pnpm 10+**。

## 本機開發

```bash
cp .env.example .env
pnpm install
pnpm dev            # http://localhost:8081
```

API 透過 Vite proxy 轉發至後端 `http://localhost:8000`（需先 `docker-compose up` 啟動後端）。

## 常用指令

```bash
pnpm dev            # dev server（含 HMR）
pnpm build          # type check + production build
pnpm typecheck      # 只跑 vue-tsc
pnpm lint           # ESLint --fix
pnpm format         # Prettier 全域格式化
pnpm gen:api        # 由後端 /api/swagger.json 生成 src/api/schema.ts
```

## 目錄結構

詳見 [REWRITE_SPEC.md §3](./REWRITE_SPEC.md#3-檔案結構)。

```
src/
├── api/         # 純 HTTP 層（不依賴 Vue / Pinia）
├── features/    # 業務切片（home / case-list / case-create / about）
├── shared/      # 跨 feature 元件 / composable / utils
├── stores/      # Pinia stores
├── router/      # vue-router 設定
├── styles/      # theme.css（Tailwind + Nuxt UI + tokens）
└── assets/      # 字型 / 圖片 / 音訊
```

## 與舊版並行

開發階段：直接連 `http://localhost:8081`。
上線階段：nginx 以 `/v2/` prefix 分流（見 spec §9）。
