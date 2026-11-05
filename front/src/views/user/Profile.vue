<template>
  <div class="profile-page">
    <el-page-header @back="$router.back()" content="个人中心" />

    <!-- 用户信息卡片 -->
    <el-card class="user-card">
      <div class="user-info">
        <div class="avatar">👤</div>
        <div class="info">
          <div class="phone">{{ userPhone }}</div>
          <div class="balance">账户余额：￥{{ userInfo.balance.toFixed(2) }}</div>
        </div>
      </div>
    </el-card>

    <!-- 功能菜单 -->
    <el-card class="menu-card">
      <el-menu :default-active="activeMenu" @select="handleMenuSelect" class="menu-list">
        <el-menu-item index="myCar">
          <el-icon><Van /></el-icon>
          <span>我的车辆</span>
        </el-menu-item>
        <el-menu-item index="favorite">
          <el-icon><Star /></el-icon>
          <span>我的收藏</span>
        </el-menu-item>
        <el-menu-item index="repair">
          <el-icon><Tools /></el-icon>
          <span>故障报修</span>
        </el-menu-item>
        <el-menu-item index="feedback">
          <el-icon><ChatDotRound /></el-icon>
          <span>意见反馈</span>
        </el-menu-item>
        <el-menu-item index="logout" class="logout-item">
          <el-icon><SwitchButton /></el-icon>
          <span>退出登录</span>
        </el-menu-item>
      </el-menu>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { mockData } from '../../utils/request'

const router = useRouter()
const activeMenu = ref('')
const userPhone = localStorage.getItem('userPhone') || '未登录'
const userInfo = ref(mockData.userInfo)

// 菜单点击事件
const handleMenuSelect = (key) => {
  if (key === 'logout') {
    ElMessageBox.confirm('确认退出当前账号？', '提示', {
      confirmButtonText: '确认退出',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      localStorage.removeItem('userPhone')
      ElMessage.success('已退出登录')
      router.push('/login')
    })
  } else {
    ElMessage.info('该功能开发中')
  }
}
</script>

<style scoped>
.profile-page {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.user-card {
  margin-top: 20px;
  background: linear-gradient(135deg, #409eff, #66b1ff);
  color: #fff;
  border: none;
  border-radius: 8px;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}
.avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
}
.info .phone {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 5px;
}
.info .balance {
  font-size: 14px;
  opacity: 0.9;
}

.menu-card {
  margin-top: 20px;
  padding: 0;
  border-radius: 8px;
}
.menu-list {
  border-right: none;
}
.menu-list .el-menu-item {
  height: 55px;
  line-height: 55px;
  border-bottom: 1px solid #f0f0f0;
}
.logout-item {
  color: #f56c6c !important;
}
</style>
