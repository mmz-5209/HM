import { createRouter, createWebHistory } from 'vue-router'
import UserLayout from '../layout/UserLayout.vue'
import AdminLayout from '../layout/AdminLayout.vue'

const routes = [
  // ========== 登录注册页 ==========
  { path: '/login', component: () => import('../views/user/Login.vue') },
  { path: '/register', component: () => import('../views/user/Register.vue') },
  { path: '/admin/login', component: () => import('../views/admin/Login.vue') },

  // ========== 用户端（带侧边栏）==========
  {
    path: '/',
    component: UserLayout,
    redirect: '/home',
    children: [
      { path: 'home', component: () => import('../views/user/Home.vue') },
      { path: 'station', component: () => import('../views/user/Station.vue') },
      { path: 'reserve/:stationId', component: () => import('../views/user/Reserve.vue') },
      { path: 'orders', component: () => import('../views/user/OrderList.vue') },
      { path: 'order/:orderId', component: () => import('../views/user/OrderDetail.vue') },
      { path: 'record', component: () => import('../views/user/Record.vue') },
      { path: 'recharge', component: () => import('../views/user/Recharge.vue') },
      { path: 'fault', component: () => import('../views/user/Fault.vue') },
      { path: 'favorite', component: () => import('../views/user/Favorite.vue') },
      { path: 'profile', component: () => import('../views/user/Profile.vue') },
      { path: 'points', component: () => import('../views/user/Points.vue') },
      // ========== 👇 新增：充电桩地图路由 ==========
      { path: 'map', component: () => import('../views/user/Map.vue') },
    ]
  },

  // ========== 管理端（带侧边栏）==========
  {
    path: '/admin',
    component: AdminLayout,
    redirect: '/admin/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/admin/Dashboard.vue') },
      { path: 'user', component: () => import('../views/admin/UserManage.vue') },
      { path: 'station', component: () => import('../views/admin/Station.vue') },
      { path: 'piles', component: () => import('../views/admin/PileManage.vue') },
      { path: 'free-piles', component: () => import('../views/admin/FreePiles.vue') },
      { path: 'order', component: () => import('../views/admin/OrderAdmin.vue') },
      { path: 'fault', component: () => import('../views/admin/FaultManage.vue') },
      { path: 'support', component: () => import('../views/admin/Support.vue') },
      { path: 'finance', component: () => import('../views/admin/Finance.vue') },
      { path: 'rule', component: () => import('../views/admin/RuleConfig.vue') },
      { path: 'setting', component: () => import('../views/admin/SystemSetting.vue') },
    ]
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userIsLogin = localStorage.getItem('userPhone')
  const adminIsLogin = localStorage.getItem('adminToken')

  // 管理端路径
  if (to.path.startsWith('/admin')) {
    if (to.path === '/admin/login') return next()
    return adminIsLogin ? next() : next('/admin/login')
  }

  // 用户端路径
  if (to.path === '/login' || to.path === '/register') return next()
  return userIsLogin ? next() : next('/login')
})

export default router

// 切换路由后回到顶部（内容区与窗口都处理）
router.afterEach(() => {
  window.scrollTo(0, 0)
  const content = document.querySelector('.content')
  if (content) content.scrollTo(0, 0)
})
