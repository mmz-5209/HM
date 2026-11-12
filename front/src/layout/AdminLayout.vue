<template>
  <div class="admin-layout">
    <!-- 左侧侧边栏 -->
    <div class="sidebar">
      <div class="sidebar-logo">⚙️ 运营后台</div>
      <el-menu
        :default-active="$route.path"
        class="sidebar-menu"
        router
        background-color="#1f2d3d"
        text-color="#bfcbd9"
        active-text-color="#409eff"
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

      <!-- 底部退出 -->
      <div class="logout-btn" @click="handleLogout">
        <el-icon><SwitchButton /></el-icon>
        <span>退出登录</span>
      </div>
    </div>

    <!-- 右侧主区域 -->
    <div class="main-wrapper">
      <!-- 顶部头部 -->
      <div class="header">
        <div class="header-left">
          <span class="admin-info">管理员：{{ adminName }}</span>
        </div>
        <div class="header-right">
          <el-icon class="header-icon"><Bell /></el-icon>
          <div class="user-info">
            <el-avatar :size="32" icon="UserFilled" />
            <span>{{ adminName }}</span>
          </div>
        </div>
      </div>

      <!-- 内容区 -->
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
const adminName = 'admin'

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
  background: #f0f2f5;
  overflow: hidden;
}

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
  font-size: 18px;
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

.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.header {
  height: 60px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  flex-shrink: 0;
}
.admin-info {
  font-size: 15px;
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

.content {
  flex: 1;
  padding: 20px 24px;
  overflow-y: auto;
}
</style>
