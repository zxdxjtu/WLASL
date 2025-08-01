import { createRouter, createWebHistory } from 'vue-router'
import TranslationView from '@/views/TranslationView.vue'
import RealtimeTranslationView from '@/views/RealtimeTranslationView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'realtime',
      component: RealtimeTranslationView,
      meta: {
        title: '实时手语识别 - Real-time Sign Language Recognition',
      },
    },
    {
      path: '/batch',
      name: 'batch',
      component: TranslationView,
      meta: {
        title: '批量手语翻译 - Batch Sign Language Translation',
      },
    },
    // 未来可以添加更多路由
    // {
    //   path: '/history',
    //   name: 'history',
    //   component: () => import('@/views/HistoryView.vue'),
    //   meta: {
    //     title: '翻译历史',
    //   },
    // },
    // {
    //   path: '/settings',
    //   name: 'settings',
    //   component: () => import('@/views/SettingsView.vue'),
    //   meta: {
    //     title: '设置',
    //   },
    // },
  ],
})

// 路由守卫 - 设置页面标题
router.beforeEach((to, from, next) => {
  if (to.meta?.title) {
    document.title = to.meta.title as string
  }
  next()
})

export default router