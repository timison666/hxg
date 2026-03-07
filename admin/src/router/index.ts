import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/layouts/IndexLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard/index.vue'),
        meta: { title: '运营概览', icon: 'DataLine' },
      },
      {
        path: 'rooms',
        name: 'Rooms',
        component: () => import('@/views/Rooms/index.vue'),
        meta: { title: '包间管理', icon: 'OfficeBuilding' },
      },
      {
        path: 'orders',
        name: 'Orders',
        component: () => import('@/views/Orders/index.vue'),
        meta: { title: '订单管理', icon: 'Document' },
      },
      {
        path: 'devices',
        name: 'Devices',
        component: () => import('@/views/Devices/index.vue'),
        meta: { title: '设备管理', icon: 'Setting' },
      },
      {
        path: 'members',
        name: 'Members',
        component: () => import('@/views/Members/index.vue'),
        meta: { title: '会员管理', icon: 'User' },
      },
      {
        path: 'marketing',
        name: 'Marketing',
        component: () => import('@/views/Marketing/index.vue'),
        meta: { title: '营销管理', icon: 'Shop' },
      },
      {
        path: 'finance',
        name: 'Finance',
        component: () => import('@/views/Finance/index.vue'),
        meta: { title: '财务统计', icon: 'Money' },
      },
      {
        path: 'system',
        name: 'System',
        component: () => import('@/views/System/index.vue'),
        meta: { title: '系统设置', icon: 'Tools' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('admin_token')
  
  if (to.path === '/login') {
    next()
  } else {
    if (!token) {
      next('/login')
    } else {
      next()
    }
  }
  
  // 设置页面标题
  if (to.meta.title) {
    document.title = `${to.meta.title} - 棋牌室预约管理系统`
  }
})

export default router
