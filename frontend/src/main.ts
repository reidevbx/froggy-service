import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ui from '@nuxt/ui/vue-plugin'

import App from './App.vue'
import router from './router'
import { initFirebaseAuth } from './shared/composables/useFirebaseAuth'
import './styles/theme.css'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(ui)

// Pinia 安裝後才能用 store；同步 Firebase user 變動到 auth store
initFirebaseAuth()

app.mount('#app')
