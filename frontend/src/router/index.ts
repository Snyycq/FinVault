import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      component: () => import('@/components/layout/AppLayout.vue'),
      children: [
        { path: '', name: 'dashboard', component: () => import('@/views/DashboardView.vue') },
        { path: 'wealth', name: 'wealth', component: () => import('@/views/WealthView.vue') },
        { path: 'income', name: 'income', component: () => import('@/views/IncomeView.vue') },
        { path: 'expense', name: 'expense', component: () => import('@/views/ExpenseView.vue') },
        { path: 'ai', name: 'ai', component: () => import('@/views/AIView.vue') },
        { path: 'settings', name: 'settings', component: () => import('@/views/SettingsView.vue') },
      ],
    },
  ],
})

export default router
