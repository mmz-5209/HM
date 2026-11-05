<template>
  <div class="login-container">
    <el-card class="login-card">
      <h2 class="title">共享充电桩预约系统</h2>

      <!-- 登录方式切换 -->
      <el-tabs v-model="activeTab" class="login-tabs">
        <!-- 方式1：账号密码登录 -->
        <el-tab-pane label="账号密码登录" name="account">
          <el-form :model="accountForm" label-width="80px" @submit.prevent autocomplete="off">
            <!-- 隐藏假输入框，误导浏览器自动填充 -->
            <input style="display:none" type="text" />
            <input style="display:none" type="password" />

            <el-form-item label="用户名">
              <el-input
                v-model="accountForm.username"
                placeholder="请输入用户名"
                clearable
                autocomplete="off"
                name="user-login-username"
              />
            </el-form-item>
            <el-form-item label="密码">
              <el-input
                v-model="accountForm.password"
                type="password"
                placeholder="请输入密码"
                show-password
                clearable
                autocomplete="new-password"
                name="user-login-password"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width: 100%" native-type="button" @click="loginByAccount">
                登 录
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 方式2：短信验证码登录 -->
        <el-tab-pane label="短信验证码登录" name="sms">
          <el-form :model="smsForm" label-width="80px" @submit.prevent autocomplete="off">
            <el-form-item label="手机号">
              <el-input
                v-model="smsForm.phone"
                placeholder="请输入手机号"
                maxlength="11"
                clearable
                autocomplete="off"
                name="user-login-phone"
              />
            </el-form-item>
            <el-form-item label="验证码">
              <el-input
                v-model="smsForm.code"
                placeholder="请输入6位验证码"
                style="width: 65%"
                autocomplete="off"
                name="user-login-code"
              >
                <template #append>
                  <el-button
                    :disabled="countdown > 0"
                    @click="sendCode"
                    native-type="button"
                  >
                    {{ countdown > 0 ? `${countdown}s后重发` : '获取验证码' }}
                  </el-button>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width: 100%" native-type="button" @click="loginBySms">
                登 录
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>

      <!-- 底部入口 -->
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

const router = useRouter()
const activeTab = ref('account')
const countdown = ref(0)

// 账号密码表单
const accountForm = ref({
  username: '',
  password: ''
})

// 短信登录表单
const smsForm = ref({
  phone: '',
  code: ''
})

// 发送验证码
const sendCode = () => {
  if (!/^1[3-9]\d{9}$/.test(smsForm.value.phone)) {
    ElMessage.error('请输入正确的手机号')
    return
  }
  ElMessage.success('验证码已发送（测试码：123456）')
  countdown.value = 60
  const timer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) clearInterval(timer)
  }, 1000)
}

// 账号密码登录
const loginByAccount = () => {
  if (!accountForm.value.username || !accountForm.value.password) {
    ElMessage.error('请输入用户名和密码')
    return
  }

  // 读取本地注册的用户列表
  const userList = JSON.parse(localStorage.getItem('userList') || '[]')
  const matchUser = userList.find(u =>
    u.username === accountForm.value.username && u.password === accountForm.value.password
  )

  if (
    (accountForm.value.username === 'user' && accountForm.value.password === '123456') ||
    matchUser
  ) {
    localStorage.setItem('userPhone', matchUser ? matchUser.phone : '13800138000')
    localStorage.setItem('userName', accountForm.value.username)
    ElMessage.success('登录成功')
    router.push('/home')
  } else {
    ElMessage.error('用户名或密码错误')
  }
}

// 短信验证码登录
const loginBySms = () => {
  if (!/^1[3-9]\d{9}$/.test(smsForm.value.phone)) {
    ElMessage.error('请输入正确的手机号')
    return
  }
  if (smsForm.value.code !== '123456') {
    ElMessage.error('验证码错误')
    return
  }
  localStorage.setItem('userPhone', smsForm.value.phone)
  localStorage.setItem('userName', '短信用户')
  ElMessage.success('登录成功')
  router.push('/home')
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  /* 背景图 + 半透明遮罩 */
  background: linear-gradient(rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.35)),
              url('../../assets/images/charging-bg.jpg') no-repeat center center;
  background-size: cover;
}
.login-card {
  width: 520px;
  padding: 30px 40px;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}
.title {
  text-align: center;
  margin-bottom: 20px;
  color: #409eff;
  font-size: 24px;
  font-weight: 600;
}
.login-tabs {
  margin-bottom: 10px;
}
.footer-link {
  text-align: center;
  font-size: 14px;
  color: #606266;
  margin-top: 10px;
}
.footer-link a {
  color: #409eff;
  text-decoration: none;
  margin-left: 5px;
}
.admin-entry {
  text-align: center;
  margin-top: 12px;
}
.admin-entry a {
  color: #909399;
  text-decoration: none;
  font-size: 14px;
}
.admin-entry a:hover {
  color: #409eff;
}
</style>
