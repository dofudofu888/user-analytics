import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/cohort',
    },
    {
      path: '/cohort',
      name: 'cohort',
      component: () => import('../views/CohortView.vue'),
    },
    {
      path: '/funnel',
      name: 'funnel',
      component: () => import('../views/FunnelView.vue'),
    },
    {
      path: '/risk',
      name: 'risk',
      component: () => import('../views/RiskView.vue'),
    },
  ],
})

export default router
