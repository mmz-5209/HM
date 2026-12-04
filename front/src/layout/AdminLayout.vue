<template>
  <div class="admin-layout">
    <!-- 左侧侧边栏 -->
    <div class="sidebar">
      <div class="sidebar-logo">
        <el-icon class="logo-icon"><DataAnalysis /></el-icon>
        <span>运营后台</span>
      </div>
      <el-menu
        :default-active="$route.path"
        class="sidebar-menu"
        router
        background-color="transparent"
        text-color="#c3d4d0"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据看板</span>
        </el-menu-item>
        <el-menu-item index="/admin/user">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/station">
          <el-icon><OfficeBuilding /></el-icon>
          <span>站点设备管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/order">
          <el-icon><Document /></el-icon>
          <span>订单管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/fault">
          <el-icon><Warning /></el-icon>
          <span>故障工单</span>
        </el-menu-item>
        <el-menu-item index="/admin/support">
          <el-icon><Headset /></el-icon>
          <span>客服消息</span>
        </el-menu-item>
        <el-menu-item index="/admin/finance">
          <el-icon><Wallet /></el-icon>
          <span>财务流水</span>
        </el-menu-item>
        <el-menu-item index="/admin/rule">
          <el-icon><Setting /></el-icon>
          <span>规则配置</span>
        </el-menu-item>
        <el-menu-item index="/admin/setting">
          <el-icon><Tools /></el-icon>
          <span>系统设置</span>
        </el-menu-item>
      </el-menu>
    </div>

    <!-- 右侧主区域 -->
    <div class="main-wrapper">
      <!-- 顶部头部 -->
      <div class="header">
        <div class="header-left">
          <span class="admin-info">管理员：{{ adminName }}</span>
        </div>
        <div class="header-right">
          <el-popover v-model:visible="noticeVisible" placement="bottom-end" :width="330" trigger="click" @show="loadNotices">
            <template #reference>
              <el-badge :value="unread" :hidden="unread === 0" class="bell-badge">
                <el-icon class="header-icon"><Bell /></el-icon>
              </el-badge>
            </template>
            <div class="notice-panel">
              <div class="notice-head">
                <span>通知消息</span>
                <el-button link type="primary" size="small" @click="markRead">全部已读</el-button>
              </div>
              <div class="notice-list">
                <div v-if="!notices.length" class="notice-empty">暂无通知</div>
                <div v-for="n in notices" :key="n.id" class="notice-item" :class="{ unread: !n.isRead }"
                  @click="onNoticeClick(n)">
                  <div class="notice-title">
                    <el-tag size="small" :type="noticeTag(n.type)">{{ n.title }}</el-tag>
                  </div>
                  <div class="notice-content">{{ n.content }}</div>
                  <div class="notice-time">{{ n.createTime }}</div>
                </div>
              </div>
            </div>
          </el-popover>
          <el-dropdown trigger="hover" class="user-dropdown" @command="onCommand">
            <div class="user-info">
              <el-avatar :size="32" icon="UserFilled" />
              <span>{{ adminName }}</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon> 退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- 内容区 -->
      <div class="content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '../api'

const router = useRouter()
const adminName = 'admin'

// ==================== 站内通知 ====================
const noticeVisible = ref(false)
const unread = ref(0)
const notices = ref([])
let timer = null

const noticeTag = (type) => ({ order: 'success', fault: 'danger', chat: 'warning' }[type] || 'info')

const loadUnread = async () => {
  try {
    const r = await adminApi.noticesUnread()
    if (r.code === 200) unread.value = r.data.unread
  } catch (e) { /* 轮询失败不打断 */ }
}

const loadNotices = async () => {
  try {
    const r = await adminApi.notices()
    if (r.code === 200) {
      notices.value = r.data.list
      unread.value = r.data.unread
    }
  } catch (e) { /* 忽略 */ }
}

const markRead = async () => {
  try {
    await adminApi.noticesRead()
    unread.value = 0
    notices.value = notices.value.map(n => ({ ...n, isRead: 1 }))
  } catch (e) { /* 忽略 */ }
}

const onNoticeClick = (n) => {
  noticeVisible.value = false
  if (!n.isRead) {
    adminApi.readNotice(n.id).catch(() => {})
    n.isRead = 1
    if (unread.value > 0) unread.value -= 1
  }
  if (n.type === 'order') router.push('/admin/order')
  else if (n.type === 'fault') router.push('/admin/fault')
  else router.push('/admin/support')
}

onMounted(() => {
  loadUnread()
  timer = setInterval(loadUnread, 15000)
})
onUnmounted(() => clearInterval(timer))

// 下拉菜单命令：退出登录
const onCommand = (cmd) => {
  if (cmd === 'logout') handleLogout()
}

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm('确认退出管理后台？', '提示', {
    confirmButtonText: '退出',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    localStorage.removeItem('adminToken')
    ElMessage.success('已退出登录')
    router.push('/admin/login')
  })
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  height: 100vh;
  background: var(--bg-grad);
  overflow: hidden;
}

.sidebar {
  width: 224px;
  background: linear-gradient(180deg, #0c2b24 0%, #10343a 100%);
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}
.sidebar-logo {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  color: #fff;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.5px;
  background: linear-gradient(135deg, rgba(14,167,123,0.25), rgba(6,182,212,0.15));
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.logo-icon { font-size: 20px; color: #5eead4; }
.sidebar-menu {
  flex: 1;
  border-right: none;
  padding: 12px 12px 0;
}
.sidebar-menu .el-menu-item {
  height: 48px;
  line-height: 48px;
  margin-bottom: 6px;
  border-radius: 12px;
  gap: 12px;
}
.sidebar-menu .el-menu-item.is-active {
  background: var(--brand-gradient);
  box-shadow: 0 8px 18px rgba(14, 167, 123, 0.32);
}
.sidebar-menu .el-menu-item:hover:not(.is-active) {
  background: rgba(255, 255, 255, 0.07);
}

.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.header {
  height: 64px;
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 26px;
  box-shadow: 0 1px 0 var(--border);
  flex-shrink: 0;
}
.admin-info {
  font-size: 15px;
  color: var(--text);
  font-weight: 600;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}
.header-icon {
  font-size: 18px;
  color: var(--text-sub);
  cursor: pointer;
}
.bell-badge { display: inline-flex; }
.notice-panel { padding: 0 4px; }
.notice-head {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 10px; font-weight: 600; color: var(--text);
}
.notice-list { max-height: 320px; overflow-y: auto; }
.notice-item {
  padding: 10px 8px; border-radius: 10px; cursor: pointer; margin-bottom: 6px;
}
.notice-item:hover { background: var(--bg-soft, #f5f7f7); }
.notice-item.unread { background: rgba(14, 167, 123, 0.08); }
.notice-title { margin-bottom: 4px; }
.notice-content { font-size: 13px; color: var(--text); line-height: 1.5; }
.notice-time { margin-top: 4px; font-size: 12px; color: var(--text-muted, #9aa5a3); }
.notice-empty { text-align: center; color: var(--text-muted, #9aa5a3); padding: 30px 0; font-size: 13px; }
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--text-sub);
  cursor: pointer;
}
.user-dropdown,
.user-dropdown :deep(.el-dropdown__trigger),
.user-dropdown :deep(.el-dropdown__trigger:focus),
.user-info,
.user-info :deep(*),
.user-avatar {
  outline: none !important;
  box-shadow: none !important;
}

.content {
  flex: 1;
  padding: 22px 26px;
  overflow-y: auto;
}
</style>
