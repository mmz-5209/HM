<template>
  <div class="login-container">
    <el-card class="login-card">
      <h2 class="title">共享充电桩预约调度系统</h2>

      <el-tabs v-model="activeTab" class="login-tabs">
        <!-- 方式1：账号密码登录 -->
        <el-tab-pane label="账号密码登录" name="account">
          <el-form :model="accountForm" label-width="80px" @submit.prevent autocomplete="off">
            <input style="display:none" type="text" />
            <input style="display:none" type="password" />

            <el-form-item label="用户名">
              <el-input v-model="accountForm.username" placeholder="请输入用户名" clearable
                autocomplete="off" name="user-login-username" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="accountForm.password" type="password" placeholder="请输入密码"
                show-password clearable autocomplete="new-password" name="user-login-password" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width: 100%" native-type="button"
                :loading="loading" @click="loginByAccount">登 录</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 方式2：短信验证码登录 -->
        <el-tab-pane label="短信验证码登录" name="sms">
          <el-form :model="smsForm" label-width="80px" @submit.prevent autocomplete="off">
            <el-form-item label="手机号">
              <el-input v-model="smsForm.phone" placeholder="请输入手机号" maxlength="11" clearable
                autocomplete="off" name="user-login-phone" />
            </el-form-item>
            <el-form-item label="验证码">
              <el-input v-model="smsForm.code" placeholder="请输入6位验证码" style="width: 65%"
                autocomplete="off" name="user-login-code">
                <template #append>
                  <el-button :disabled="countdown > 0" @click="sendCode" native-type="button">
                    {{ countdown > 0 ? `${countdown}s后重发` : '获取验证码' }}
                  </el-button>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width: 100%" native-type="button"
                :loading="loading" @click="loginBySms">登 录</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>

      <div class="footer-link">
        <span>还没有账号？</span>
        <router-link to="/register">立即注册</router-link>
      </div>
      <div class="admin-entry">
        <router-link to="/admin/login">管理员入口</router-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { userApi } from '../../api'

const router = useRouter()
const activeTab = ref('account')
const countdown = ref(0)
const loading = ref(false)

const accountForm = ref({ username: '', password: '' })
const smsForm = ref({ phone: '', code: '' })

// 发送验证码（后端固定返回测试码 123456）
const sendCode = async () => {
  if (!/^1[3-9]\d{9}$/.test(smsForm.value.phone)) {
    ElMessage.error('请输入正确的手机号')
    return
  }
  const res = await userApi.sendCode(smsForm.value.phone)
  if (res.code === 200) {
    ElMessage.success(`验证码已发送（测试码 ${res.data.code}）`)
    countdown.value = 60
    const timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) clearInterval(timer)
    }, 1000)
  } else {
    ElMessage.error(res.msg)
  }
}

// 账号密码登录
const loginByAccount = async () => {
  if (!accountForm.value.username || !accountForm.value.password) {
    ElMessage.error('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    const res = await userApi.loginByAccount(accountForm.value.username, accountForm.value.password)
    if (res.code === 200) {
      localStorage.setItem('userPhone', res.data.phone)
      localStorage.setItem('userName', res.data.user.nickname || accountForm.value.username)
      ElMessage.success('登录成功')
      router.push('/home')
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}

// 短信登录
const loginBySms = async () => {
  if (!/^1[3-9]\d{9}$/.test(smsForm.value.phone)) {
    ElMessage.error('请输入正确的手机号')
    return
  }
  if (!smsForm.value.code) {
    ElMessage.error('请输入验证码')
    return
  }
  loading.value = true
  try {
    const res = await userApi.loginBySms(smsForm.value.phone, smsForm.value.code)
    if (res.code === 200) {
      localStorage.setItem('userPhone', res.data.phone)
      localStorage.setItem('userName', res.data.user.nickname || '充电用户')
      ElMessage.success('登录成功')
      router.push('/home')
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.35)),
              url('../../assets/images/charging-bg.jpg') no-repeat center center;
  background-size: cover;
}
.login-card {
  width: 520px;
  padding: 34px 42px;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-hover);
  border: 1px solid var(--border);
}
.title {
  text-align: center;
  margin-bottom: 22px;
  background: var(--brand-gradient);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  font-size: 25px;
  font-weight: 700;
  letter-spacing: 0.5px;
}
.login-tabs { margin-bottom: 10px; }
.footer-link {
  text-align: center;
  font-size: 14px;
  color: var(--text-sub);
  margin-top: 10px;
}
.footer-link a { color: var(--brand-1); text-decoration: none; margin-left: 5px; font-weight: 500; }
.admin-entry { text-align: center; margin-top: 12px; }
.admin-entry a { color: var(--text-muted); text-decoration: none; font-size: 14px; }
.admin-entry a:hover { color: var(--brand-1); }
</style>
