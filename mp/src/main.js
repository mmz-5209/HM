import { createSSRApp } from 'vue'
import App from './App.vue'

// 用户端受保护页面（Tab 首页/站点 与登录注册页除外）
const USER_PAGES = new Set([
  'pages/reserve/index',
  'pages/reserve/new',
  'pages/order/list',
  'pages/order/detail',
  'pages/record/index',
  'pages/recharge/index',
  'pages/fault/index',
  'pages/favorite/index',
  'pages/points/index',
  'pages/profile/index',
  'pages/support/index',
  'pages/notice/index',
])

function currentRoute() {
  if (typeof getCurrentPages !== 'function') return ''
  const pages = getCurrentPages()
  const page = pages[pages.length - 1]
  return page ? page.route || '' : ''
}

// 防止 onLoad + onShow 连续触发两次跳转，造成卡顿
let lastGuardAt = 0
function redirect(url) {
  const now = Date.now()
  if (now - lastGuardAt < 800) return
  lastGuardAt = now
  uni.reLaunch({ url })
}

function guard() {
  const route = currentRoute()
  if (!route) return
  if (route.indexOf('pages/admin/') === 0 && route !== 'pages/admin/login') {
    if (!uni.getStorageSync('adminToken')) redirect('/pages/admin/login')
    return
  }
  if (route === 'pages/settings/api') {
    if (!uni.getStorageSync('userPhone') && !uni.getStorageSync('adminToken')) redirect('/pages/login/login')
    return
  }
  if (USER_PAGES.has(route) && !uni.getStorageSync('userPhone')) redirect('/pages/login/login')
}

export function createApp() {
  const app = createSSRApp(App)

  // onLoad 在页面渲染前触发，拦截更早、无闪烁；onShow 兜底（tab 切回等场景）
  app.mixin({
    onLoad() { guard() },
    onShow() { guard() },
  })

  return { app }
}
