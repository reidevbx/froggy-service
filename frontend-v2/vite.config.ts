import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import ui from '@nuxt/ui/vite'

// 純 Vue 3 + Vite 模式（非 Nuxt）。Nuxt UI 的 Vite plugin 會自動處理：
//   - Tailwind CSS 4 整合（內含 @tailwindcss/vite）
//   - Nuxt UI 元件 auto-import（UButton / UInput / UTable…）
//   - Iconify icon 載入
// 對應 main.ts 註冊 @nuxt/ui/vue-plugin。
export default defineConfig({
  plugins: [
    vue(),
    ui({
      // 語意色對應 theme.css 中定義的 froggy-pink 色階
      ui: {
        colors: {
          primary: 'froggy-pink',
          neutral: 'slate',
        },
      },
    }),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    host: '0.0.0.0',
    port: 8081,
    // dev 期由本機直連 v2 dev server；正式上線後改由 nginx 走 /v2/ 路徑分流
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
