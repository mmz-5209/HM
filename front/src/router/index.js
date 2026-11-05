import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // ========== 用户端页面 ==========
  { path: '/login', component: () => import('../views/user/Login.vue') },
  { path: '/register', component: () => import('../views/user/Register.vue') },
  { path: '/', redirect: '/home' },
  { path: '/home', component: () => import('../views/user/Home.vue') },
  { path: '/reserve/:stationId', component: () => import('../views/user/Reserve.vue') },
  { path: '/orders', component: () => import('../views/user/OrderList.vue') },
  { path: '/order/:orderId', component: () => import('../views/user/OrderDetail.vue') },
  { path: '/profile', component: () => import('../views/user/Profile.vue') },

  // ========== 管理端页面 ==========
  { path: '/admin/login', component: () => import('../views/admin/Login.vue') },
  { path: '/admin/dashboard', component: () => import('../views/admin/Dashboard.vue') },
  { path: '/admin/station', component: () => import('../views/admin/Station.vue') },
  { path: '/admin/order', component: () => import('../views/admin/OrderAdmin.vue') },
  { path: '/admin/rule', component: () => import('../views/admin/RuleConfig.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 两端完全隔离的路由守卫，互不干扰
router.beforeEach((to, from, next) => {
  const userIsLogin = localStorage.getItem('userPhone')
  const adminIsLogin = localStorage.getItem('adminToken')

  // 1. 先处理所有管理端路径
  if (to.path.startsWith('/admin')) {
    // 管理端登录页直接放行
    if (to.path === '/admin/login') {
      return next()
    }
    // 未登录跳管理端登录页
    if (!adminIsLogin) {
      return next('/admin/login')
    }
    return next()
  }

  // 2. 处理用户端路径
  // 用户登录页、注册页直接放行
  if (to.path === '/login' || to.path === '/register') {
    return next()
  }
  // 未登录跳用户登录页
  if (!userIsLogin) {
    return next('/login')
  }
  next()
})

export default router
