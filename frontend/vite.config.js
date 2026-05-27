import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { VitePWA } from 'vite-plugin-pwa'

// 取代原 vue.config.js（vue-cli）。Vite 原生支援 dart-sass，
// 解決 node-sass 在 arm64 無 binary 的問題。
// API 仍透過 nginx proxy（/api → backend）統一入口，故此處不另設 proxy。
export default defineConfig({
  plugins: [
    vue(),
    VitePWA({ registerType: 'autoUpdate' })
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    host: '0.0.0.0',
    port: 8080,
    hmr: true,
    // 容器內掛載 volume，需 polling 才能偵測檔案變動
    watch: { usePolling: true, interval: 1000 }
  }
})
