import { fileURLToPath, URL } from 'node:url'
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import { VitePWA } from 'vite-plugin-pwa'

// 取代原 vue.config.js（vue-cli）。Vite 原生支援 dart-sass，
// 解決 node-sass 在 arm64 無 binary 的問題。
// API 仍透過 nginx proxy（/api → backend）統一入口，故此處不另設 proxy。
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  // 靜態資源 base URL（圖片/字型/音訊）。可由 VITE_ASSET_BASE 覆寫，預設沿用原 GCS。
  // 供 SASS 的 url() 使用（JS/template 則用 src/config.js 的 ASSET_BASE）。
  const assetBase =
    env.VITE_ASSET_BASE || 'https://storage.googleapis.com/froggy-service/frontend'

  return {
    plugins: [
      vue(),
      VitePWA({
        registerType: 'autoUpdate',
        workbox: {
          // 提高 precache 單檔上限（element-plus + highcharts 打包後 bundle 較大）
          maximumFileSizeToCacheInBytes: 5 * 1024 * 1024
        }
      })
    ],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      }
    },
    define: {
      // 注入全域常數供 JS/template 使用（與 src/config.js 的 ASSET_BASE 一致）
      __ASSET_BASE__: JSON.stringify(assetBase)
    },
    css: {
      preprocessorOptions: {
        sass: {
          // 注入 SASS 全域變數，供各組件 style 的 url() 引用
          additionalData: `$asset-base: "${assetBase}"\n`
        }
      }
    },
    server: {
      host: '0.0.0.0',
      port: 8080,
      hmr: true,
      // 容器內掛載 volume，需 polling 才能偵測檔案變動
      watch: { usePolling: true, interval: 1000 }
    }
  }
})
