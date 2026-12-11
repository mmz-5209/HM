<template>
  <div class="admin-login-container">
    <el-card class="login-card">
      <h2 class="title">共享充电桩预约调度系统</h2>
      <el-form :model="loginForm" label-width="90px" @submit.prevent autocomplete="off">
        <input style="display: none" type="text" />
        <input style="display: none" type="password" />

        <el-form-item label="管理员账号">
          <el-input v-model="loginForm.username" placeholder="请输入管理员账号" clearable
            autocomplete="off" name="admin-username" />
        </el-form-item>

        <el-form-item label="登录密码">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入登录密码"
            show-password clearable autocomplete="new-password" name="admin-password" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" style="width: 100%" native-type="button"
            :loading="loading" @click="handleLogin">登 录</el-button>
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
import { adminApi } from '../../api'

const router = useRouter()
const loading = ref(false)
const loginForm = ref({ username: '', password: '' })

const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.error('请输入账号和密码')
    return
  }
  loading.value = true
  try {
    const res = await adminApi.login(loginForm.value.username, loginForm.value.password)
    if (res.code === 200) {
      localStorage.setItem('adminToken', res.data.token)
      localStorage.setItem('adminName', res.data.username)
      ElMessage.success('登录成功')
      router.push('/admin/dashboard')
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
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
  padding: 34px 40px;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-hover);
  border: 1px solid var(--border);
}
.title {
  text-align: center;
  margin-bottom: 30px;
  background: var(--brand-gradient);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  font-size: 23px;
  font-weight: 700;
  letter-spacing: 0.5px;
}
.back-entry { text-align: center; margin-top: 10px; }
.back-entry a { color: var(--text-muted); text-decoration: none; font-size: 14px; }
.back-entry a:hover { color: #0ea77b; }
</style>
