# CLAUDE.md

本檔案提供 Claude Code 在此專案工作時的指引。

## 語言規則

- **一律使用繁體中文回覆，禁止使用簡體字。** 包含說明、註解、commit 訊息與文件。
- 技術術語、套件名、指令、程式碼維持原文（英文），不需翻譯。

## 專案概述

Froggy Service 是市民陳情／案件管理系統（議員辦公室使用）。

- **後端**：Django 2.2 + DRF，Python 3.8（位於 `backend/`）
- **前端**：Vue 2.5 + Element UI + Vuex，Node 10（位於 `frontend/`）
- **核心領域**：`Case` 案件模型 + django-fsm 狀態機（draft → arranged → closed/disapproved）
- **部署**：Docker + Helm/K8s + GCP Cloud Build + GCS

## 本機開發（Apple Silicon / arm64 注意事項）

此專案為 2019 年的舊專案，依賴多為 amd64-only，在 arm64 Mac 上需特別處理：

- **不要用 `docker-compose up --build`**：`psycopg2-binary==2.8.6` 在 arm64 無 wheel、編譯失敗。
  改用 `make pull-cache` 拉團隊預建的 amd64 image，透過 Rosetta 模擬執行。
- **frontend 需 `platform: linux/amd64`**：`node-sass==4.13.1` 在 arm64 無 binary，
  node-gyp 編譯會失敗導致容器重啟迴圈。`docker-compose.yml` 已加此設定。
- 啟動前須先 `cp .env.example .env`。

啟動流程：
```
cp .env.example .env
make pull-cache
docker-compose up        # 不要加 --build
```

服務入口：主站 http://localhost/、後端 http://localhost:8000/api/swagger/、
Django admin http://localhost:8000/admin/（test@test.test / 123456）。

## 已知問題

- 前端圖片／字型硬編碼指向 `storage.googleapis.com/froggy-service/...`，
  該 GCS bucket 已關閉公開存取（回 403），本機無法顯示。詳見 `REFACTORING_PLAN.md`。

## 相關文件

- `REFACTORING_PLAN.md`：現代化遷移計畫（依賴皆 EOL，待逐層升級）。
