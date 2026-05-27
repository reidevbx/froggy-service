import { createApp } from 'vue'
import axios from 'axios'
import moment from 'moment'

import ElementPlus from 'element-plus'
import zhTw from 'element-plus/es/locale/lang/zh-tw'
import 'element-plus/dist/index.css'

import VueLazyload from 'vue3-lazyload'
import { library } from '@fortawesome/fontawesome-svg-core'
import { faAngleDoubleDown, faHome, faVolumeUp, faVolumeOff } from '@fortawesome/free-solid-svg-icons'
import { faGithub } from '@fortawesome/free-brands-svg-icons'
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'

import store from '@/store'
import router from '@/router'
import App from '@/App.vue'
import { ASSET_BASE } from '@/config'

axios.defaults.xsrfCookieName = 'csrftoken'
axios.defaults.xsrfHeaderName = 'X-CSRFToken'
window.axios = axios
window.router = router

library.add(faAngleDoubleDown, faGithub, faHome, faVolumeUp, faVolumeOff)

const app = createApp(App)

// Vue 3 改用 app.config.globalProperties 取代 Vue.prototype
app.config.globalProperties.$axios = axios
app.config.globalProperties.$http = axios
app.config.globalProperties.$moment = moment
// 靜態資源 base（template 用 $assetBase，JS 用 config.js 的 ASSET_BASE）
app.config.globalProperties.$assetBase = ASSET_BASE

app.component('font-awesome-icon', FontAwesomeIcon)

app.use(store)
app.use(router)
app.use(ElementPlus, { locale: zhTw })
app.use(VueLazyload, {
  loading: new URL('@/assets/images/loading.gif', import.meta.url).href,
  attempt: 1
})

// Sentry：vue-raven → @sentry/vue（Vite 環境變數改用 VITE_ 前綴）
if (import.meta.env.PROD && import.meta.env.VITE_SENTRY_PUBLIC_DSN) {
  import('@sentry/vue').then((Sentry) => {
    Sentry.init({ app, dsn: import.meta.env.VITE_SENTRY_PUBLIC_DSN })
  })
}

// Google Analytics：vue-analytics → vue-gtag
if (import.meta.env.PROD && import.meta.env.VITE_GOOGLE_ANALYTICS) {
  import('vue-gtag').then(({ default: VueGtag }) => {
    app.use(VueGtag, { config: { id: import.meta.env.VITE_GOOGLE_ANALYTICS } }, router)
  })
}

app.mount('#app')
