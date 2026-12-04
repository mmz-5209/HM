<template>
  <div class="home-layout">
    <!-- 左侧常驻任务导航栏 -->
    <div class="sidebar">
      <div class="sidebar-logo">
        <el-icon class="logo-icon"><Lightning /></el-icon>
        <span>充电桩系统</span>
      </div>

      <!-- 导航菜单（仅页面跳转项） -->
      <el-menu
        :default-active="$route.path"
        class="sidebar-menu"
        router
        background-color="transparent"
        text-color="#c3d4d0"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/home">
          <el-icon><HomeFilled /></el-icon>
          <span>首页看板</span>
        </el-menu-item>
        <el-menu-item index="/map">
          <el-icon><LocationInformation /></el-icon>
          <span>充电桩地图</span>
        </el-menu-item>
        <el-menu-item index="/station">
          <el-icon><List /></el-icon>
          <span>充电站列表</span>
        </el-menu-item>
        <el-menu-item index="/orders">
          <el-icon><Document /></el-icon>
          <span>我的预约</span>
        </el-menu-item>
        <el-menu-item index="/record">
          <el-icon><Timer /></el-icon>
          <span>充电记录</span>
        </el-menu-item>
        <el-menu-item index="/recharge">
          <el-icon><Wallet /></el-icon>
          <span>充值记录</span>
        </el-menu-item>
        <el-menu-item index="/fault">
          <el-icon><Warning /></el-icon>
          <span>故障报修</span>
        </el-menu-item>
        <el-menu-item index="/favorite">
          <el-icon><Star /></el-icon>
          <span>我的收藏</span>
        </el-menu-item>
      </el-menu>

    </div>

    <!-- 右侧主内容区 -->
    <div class="main-wrapper">
      <!-- 顶部头部 -->
      <div class="header">
        <div class="header-left">
          <span class="welcome">欢迎回来，{{ userName }}</span>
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
                <span>消息通知</span>
                <el-button link type="primary" size="small" @click="markRead">全部已读</el-button>
              </div>
              <div class="notice-list">
                <div v-if="!notices.length" class="notice-empty">暂无消息</div>
                <div v-for="n in notices" :key="n.id" class="notice-item" :class="{ unread: !n.isRead }"
                  @click="onNoticeClick(n)">
                  <div class="notice-title">{{ n.title }}</div>
                  <div class="notice-content">{{ n.content }}</div>
                  <div class="notice-time">{{ n.createTime }}</div>
                </div>
              </div>
            </div>
          </el-popover>
          <el-dropdown trigger="hover" class="user-dropdown" @command="onUserCommand">
            <div class="user-info">
              <el-avatar :size="32" :src="userStore.avatar" icon="UserFilled" class="user-avatar" @click.stop="pickAvatar" />
              <span>{{ userName }}</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon> 修改个人信息
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon> 退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <input ref="avatarInput" type="file" accept="image/*" hidden @change="onAvatarChange" />
        </div>
      </div>

      <!-- 子页面内容渲染区 -->
      <div class="content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </div>

    <!-- 头像裁剪弹窗 -->
    <AvatarCropper v-model="cropperVisible" :image-url="cropperImage" @confirm="onCropperConfirm" />
    <!-- 在线客服悬浮入口 -->
    <SupportChat ref="supportRef" />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import AvatarCropper from '../components/AvatarCropper.vue'
import SupportChat from '../components/SupportChat.vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userApi } from '../api'
import { userStore, setAvatar } from '../store/user'

const router = useRouter()
const userName = localStorage.getItem('userName') || '用户'
const avatarInput = ref(null)
const supportRef = ref(null)

// ==================== 消息通知 ====================
const noticeVisible = ref(false)
const unread = ref(0)
const notices = ref([])
let noticeTimer = null

const loadUnread = async () => {
  try {
    const r = await userApi.noticesUnread()
    if (r.code === 200) unread.value = r.data.unread
  } catch (e) { /* 忽略 */ }
}

const loadNotices = async () => {
  try {
    const r = await userApi.notices()
    if (r.code === 200) {
      notices.value = r.data.list
      unread.value = r.data.unread
    }
  } catch (e) { /* 忽略 */ }
}

const markRead = async () => {
  try {
    await userApi.noticesRead()
    unread.value = 0
    notices.value = notices.value.map(n => ({ ...n, isRead: 1 }))
  } catch (e) { /* 忽略 */ }
}

const onNoticeClick = (n) => {
  noticeVisible.value = false
  if (!n.isRead) {
    userApi.readNotice(n.id).catch(() => {})
    n.isRead = 1
    if (unread.value > 0) unread.value -= 1
  }
  if (n.refType === 'order') router.push(`/order/${n.refId}`)
  else if (n.refType === 'session') supportRef.value?.openChat()
}

onMounted(() => {
  loadUnread()
  noticeTimer = setInterval(loadUnread, 15000)
})
onUnmounted(() => clearInterval(noticeTimer))

// 进入页面时以后端头像为准，同步到全局状态与本地缓存
onMounted(async () => {
  try {
    const res = await userApi.info()
    if (res.code === 200 && res.data.avatar) {
      setAvatar(res.data.avatar)
    }
  } catch (e) {
    /* 拉取失败不阻塞页面 */
  }
})

// 点击头像：打开本地文件选择
const pickAvatar = () => {
  if (avatarInput.value) avatarInput.value.click()
  // 点击后让当前元素失焦，避免残留焦点框
  const active = document.activeElement
  if (active && typeof active.blur === 'function') active.blur()
}

// 选择图片后先打开裁剪弹窗，确认后再上传
const cropperVisible = ref(false)
const cropperImage = ref('')
const onAvatarChange = (e) => {
  const file = e.target.files && e.target.files[0]
  e.target.value = ''
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    cropperImage.value = reader.result
    cropperVisible.value = true
  }
  reader.onerror = () => ElMessage.error('图片读取失败，请换一张试试')
  reader.readAsDataURL(file)
}

// 裁剪确认后上传
const onCropperConfirm = async (blob) => {
  try {
    const res = await userApi.uploadAvatar(blob)
    if (res.code === 200) {
      setAvatar(res.data.avatar)
      ElMessage.success('头像已更新')
      cropperVisible.value = false
    } else {
      ElMessage.error(res.msg || '头像上传失败')
    }
  } catch (err) {
    ElMessage.error(err.message || '头像上传失败')
  }
}

// 下拉菜单命令：修改资料 / 退出登录
const onUserCommand = (cmd) => {
  if (cmd === 'profile') router.push('/profile')
  else if (cmd === 'logout') handleLogout()
}

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm('确认退出当前账号？', '提示', {
    confirmButtonText: '退出',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    localStorage.removeItem('userPhone')
    localStorage.removeItem('userName')
    setAvatar('')
    ElMessage.success('已退出登录')
    router.push('/login')
  })
}
</script>

<style scoped>
.home-layout {
  display: flex;
  height: 100vh;
  background: var(--bg-grad);
  overflow: hidden;
}

/* 左侧侧边栏：品牌深色渐变 */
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
  font-size: 17px;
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
/* 激活项：品牌渐变胶囊 */
.sidebar-menu .el-menu-item.is-active {
  background: var(--brand-gradient);
  box-shadow: 0 8px 18px rgba(14, 167, 123, 0.32);
}
.sidebar-menu .el-menu-item:hover:not(.is-active) {
  background: rgba(255, 255, 255, 0.07);
}

/* 右侧主区域 */
.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 顶部头部 */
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
.welcome {
  font-size: 16px;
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
.notice-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; font-weight: 600; color: var(--text); }
.notice-list { max-height: 320px; overflow-y: auto; }
.notice-item { padding: 10px 8px; border-radius: 10px; cursor: pointer; margin-bottom: 6px; }
.notice-item:hover { background: #f5f7f7; }
.notice-item.unread { background: rgba(14, 167, 123, 0.08); }
.notice-title { font-size: 14px; font-weight: 600; color: var(--text); margin-bottom: 4px; }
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
.user-avatar {
  cursor: pointer;
}
.user-dropdown {
  outline: none;
}
/* 去掉头像/昵称触发区点击后残留的焦点框（outline 与 focus 阴影） */
.user-dropdown,
.user-dropdown :deep(.el-dropdown__trigger),
.user-dropdown :deep(.el-dropdown__trigger:focus),
.user-info,
.user-info :deep(*),
.user-avatar,
.user-avatar:focus {
  outline: none !important;
  box-shadow: none !important;
}

/* 内容区 */
.content {
  flex: 1;
  padding: 22px 26px;
  overflow-y: auto;
}
</style>
