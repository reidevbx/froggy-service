import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

// 路由 lazy load；新頁面採新路徑，最終由 nginx 接 /v2/* prefix。
// 路徑與舊版對齊（/home、/cases、/create、/about），方便最後階段直接接管。
const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: { name: 'home' },
  },
  {
    path: '/home/:success?',
    name: 'home',
    component: () => import('@/features/home/HomePage.vue'),
  },
  {
    path: '/cases',
    name: 'case-list',
    component: () => import('@/features/case-list/CaseListPage.vue'),
  },
  {
    path: '/create',
    name: 'case-create',
    component: () => import('@/features/case-create/CreateCasePage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/about',
    name: 'about',
    component: () => import('@/features/about/AboutPage.vue'),
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: { name: 'home' },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ left: 0, top: 0 }),
})

export default router
