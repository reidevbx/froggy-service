import { createRouter, createWebHistory } from 'vue-router'

import Home from '@/views/Home.vue'
import CaseListPage from '@/views/CaseListPage.vue'
import AboutPage from '@/views/AboutPage.vue'
import InputDialogPage from '@/views/InputDialogPage.vue'

const routes = [
  { path: '/home/:success?', name: 'home', component: Home },
  { path: '/create', name: 'create', component: InputDialogPage },
  { path: '/cases', name: 'cases', component: CaseListPage },
  { path: '/about', name: 'about', component: AboutPage },
  // vue-router 4：萬用路由語法改變，置於最後
  { path: '/:pathMatch(.*)*', redirect: { name: 'home', params: { success: '' } } }
]

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior () { return { left: 0, top: 0 } },
  routes
})

export default router
