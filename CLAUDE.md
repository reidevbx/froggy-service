# CLAUDE.md

本檔案提供 Claude Code 在此專案工作時的指引。

## 語言規則

- **一律使用繁體中文回覆，禁止使用簡體字。** 包含說明、註解、commit 訊息與文件。
- 技術術語、套件名、指令、程式碼維持原文（英文），不需翻譯。

## 專案概述

Froggy Service 是市民陳情／案件管理系統（議員辦公室使用）。

- **後端**：Django 4.2 + DRF，Python 3.12，gunicorn（位於 `backend/`）
- **前端**：Vue 3 + Vite + pnpm + Nuxt UI（Tailwind CSS 4），Node 22（位於 `frontend-v2/`）
- **核心領域**：`Case` 案件模型 + django-fsm 狀態機（draft → arranged → closed/disapproved），
  承辦後台用 Django admin
- **部署**：前端 Cloudflare Pages、後端 Cloud Run（見 `DEPLOY.md`）；
  media 走 GCS、static 走 whitenoise、cache 用 Django DB cache（無 Redis）

## 本機開發

後端 arm64 原生 build（psycopg[binary] 有 arm64 wheel）；前端 Vue 3 + Vite + pnpm。

啟動流程：
```
cp .env.example .env
docker-compose up --build
```

服務入口：
- 前端（dev server）：http://localhost:8081
- 後端 API / Swagger：http://localhost:8000/api/swagger/
- Django admin：http://localhost:8000/admin/（test@test.test / 123456）

前端 dev server 的 `/api` 由 Vite proxy 轉發到後端（`VITE_DEV_API_TARGET`，同源免 CORS）。
本機 compose 服務：`backend`、`frontend-v2`、`postgres`。

## 已知問題

- Django admin 的 favicon 硬編碼指向已關閉公開存取的 GCS bucket
  （`backend/templates/admin/base_site.html`），會 404 但不影響功能。

## 相關文件

- `DEPLOY.md`：部署指南（前端 Cloudflare Pages、後端 Cloud Run）。
- `REFACTORING_PLAN.md`：現代化遷移計畫。
