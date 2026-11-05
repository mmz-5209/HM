<template>
  <div class="admin-login-container">
    <el-card class="login-card">
      <h2 class="title">充电桩运营管理后台</h2>
      <!-- 表单加autocomplete="off" -->
      <el-form :model="loginForm" label-width="90px" @submit.prevent autocomplete="off">
        <!-- 隐藏的假输入框，误导浏览器，阻止自动填充 -->
        <input style="display: none" type="text" />
        <input style="display: none" type="password" />

        <el-form-item label="管理员账号">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入管理员账号"
            clearable
            autocomplete="off"
            name="admin-username"
          />
        </el-form-item>

        <el-form-item label="登录密码">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入登录密码"
            show-password
            clearable
            autocomplete="new-password"
            name="admin-password"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" style="width: 100%" native-type="button" @click="handleLogin">
            登 录
          </el-button>
        </el-form-item>

        <div class="back-entry">
          <router-link to="/login">返回用户端</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loginForm = ref({
  username: '',
  password: ''
})

const handleLogin = () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.error('请输入账号和密码')
    return
  }
  if (
    loginForm.value.username === 'admin' &&
    loginForm.value.password === '123456'
  ) {
    localStorage.setItem('adminToken', 'admin-token')
    ElMessage.success('登录成功')
    router.push('/admin/dashboard')
  } else {
    ElMessage.error('账号或密码错误')
  }
}
</script>

<style scoped>
.admin-login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.35)),
              url('../../assets/images/charging-bg.jpg') no-repeat center center;
  background-size: cover;
}
.login-card {
  width: 480px;
  padding: 30px 40px;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}
.title {
  text-align: center;
  margin-bottom: 30px;
  color: #303133;
  font-size: 22px;
  font-weight: 600;
}
.back-entry {
  text-align: center;
  margin-top: 10px;
}
.back-entry a {
  color: #909399;
  text-decoration: none;
  font-size: 14px;
}
.back-entry a:hover {
  color: #409eff;
}
</style>
