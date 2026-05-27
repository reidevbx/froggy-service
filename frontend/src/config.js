// 靜態資源（圖片/字型/音訊）的 base URL。
// 原本散落在各組件硬編碼指向 storage.googleapis.com/froggy-service，
// 現集中為可配置：透過 Vite 環境變數 VITE_ASSET_BASE 覆寫（預設沿用原 GCS）。
// 注意：原 GCS bucket 已關閉公開存取，正式使用時應設定 VITE_ASSET_BASE
// 指向可用的素材來源（自有 bucket / CDN / 本地 public 目錄）。
export const ASSET_BASE =
  import.meta.env.VITE_ASSET_BASE ||
  'https://storage.googleapis.com/froggy-service/frontend'

// 組出資源完整 URL，path 不需前導斜線，例如 asset('images/about/card_logo.png')
export function asset(path) {
  return `${ASSET_BASE}/${path}`
}
