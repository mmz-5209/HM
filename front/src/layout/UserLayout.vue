<template>
  <div class="home-layout">
    <!-- 左侧常驻任务导航栏 -->
    <div class="sidebar">
      <div class="sidebar-logo">🔋 充电桩系统</div>

      <!-- 导航菜单（仅页面跳转项） -->
      <el-menu
        :default-active="$route.path"
        class="sidebar-menu"
        router
        background-color="#1f2d3d"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <el-menu-item index="/home">
          <el-icon><HomeFilled /></el-icon>
          <span>首页看板</span>
        </el-menu-item>
        <el-menu-item index="/station">
          <el-icon><Location /></el-icon>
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
        <el-menu-item index="/fault">
          <el-icon><Warning /></el-icon>
          <span>故障报修</span>
        </el-menu-item>
        <el-menu-item index="/favorite">
          <el-icon><Star /></el-icon>
          <span>我的收藏</span>
        </el-menu-item>
        <el-menu-item index="/profile">
          <el-icon><User /></el-icon>
          <span>个人中心</span>
        </el-menu-item>
        <el-menu-item index="/map">
        <el-icon><LocationInformation /></el-icon>
        <span>充电桩地图</span>
        </el-menu-item>
      </el-menu>

      <!-- 底部退出登录按钮（独立，不参与路由跳转） -->
      <div class="logout-btn" @click="handleLogout">
        <el-icon><SwitchButton /></el-icon>
        <span>退出登录</span>
      </div>
    </div>

    <!-- 右侧主内容区 -->
    <div class="main-wrapper">
      <!-- 顶部头部 -->
      <div class="header">
        <div class="header-left">
          <span class="welcome">欢迎回来，{{ userName }} 👋</span>
        </div>
        <div class="header-right">
          <el-input placeholder="搜索充电站" style="width: 260px" clearable />
          <el-icon class="header-icon"><Bell /></el-icon>
          <div class="user-info">
            <el-avatar :size="32" icon="UserFilled" />
            <span>{{ userName }}</span>
          </div>
        </div>
      </div>

      <!-- 子页面内容渲染区 -->
      <div class="content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userName = localStorage.getItem('userName') || '用户'

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm('确认退出当前账号？', '提示', {
    confirmButtonText: '退出',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    localStorage.removeItem('userPhone')
    localStorage.removeItem('userName')
    ElMessage.success('已退出登录')
    router.push('/login')
  })
}
</script>

<style scoped>
.home-layout {
  display: flex;
  height: 100vh;
  background: #f5f7fa;
  overflow: hidden;
}

/* 左侧侧边栏 */
.sidebar {
  width: 220px;
  background: #1f2d3d;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}
.sidebar-logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  background: #17202c;
}
.sidebar-menu {
  flex: 1;
  border-right: none;
}
.sidebar-menu .el-menu-item {
  height: 50px;
  line-height: 50px;
}

/* 底部退出按钮 */
.logout-btn {
  height: 54px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 20px;
  color: #bfcbd9;
  font-size: 14px;
  cursor: pointer;
  border-top: 1px solid #2d3a4b;
  transition: all 0.2s;
}
.logout-btn:hover {
  background: #2d3a4b;
  color: #f56c6c;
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
  height: 60px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  flex-shrink: 0;
}
.welcome {
  font-size: 16px;
  color: #303133;
  font-weight: 500;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}
.header-icon {
  font-size: 18px;
  color: #606266;
  cursor: pointer;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

/* 内容区 */
.content {
  flex: 1;
  padding: 20px 24px;
  overflow-y: auto;
}
</style>
