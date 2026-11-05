<template>
  <div class="register-container">
    <el-card class="register-card">
      <h2 class="title">用户注册</h2>
      <el-form :model="registerForm" label-width="90px" @submit.prevent autocomplete="off">
        <!-- 隐藏假输入框，阻止自动填充 -->
        <input style="display:none" type="text" />
        <input style="display:none" type="password" />

        <el-form-item label="用户名">
          <el-input
            v-model="registerForm.username"
            placeholder="请设置用户名"
            clearable
            autocomplete="off"
            name="user-register-username"
          />
        </el-form-item>

        <el-form-item label="手机号">
          <el-input
            v-model="registerForm.phone"
            placeholder="请输入手机号"
            maxlength="11"
            clearable
            autocomplete="off"
            name="user-register-phone"
          />
        </el-form-item>

        <el-form-item label="验证码">
          <el-input
            v-model="registerForm.code"
            placeholder="请输入6位验证码"
            style="width: 65%"
            autocomplete="off"
            name="user-register-code"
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

        <el-form-item label="设置密码">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="请设置6-16位密码"
            show-password
            clearable
            autocomplete="new-password"
            name="user-register-password"
          />
        </el-form-item>

        <el-form-item label="确认密码">
          <el-input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            show-password
            clearable
            autocomplete="new-password"
            name="user-register-confirm"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" style="width: 100%" native-type="button" @click="handleRegister">
            注 册
          </el-button>
        </el-form-item>
      </el-form>

      <div class="footer-link">
        <span>已有账号？</span>
        <router-link to="/login">立即登录</router-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const countdown = ref(0)
const registerForm = ref({
  username: '',
  phone: '',
  code: '',
  password: '',
  confirmPassword: ''
})

// 发送验证码
const sendCode = () => {
  if (!/^1[3-9]\d{9}$/.test(registerForm.value.phone)) {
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

// 注册提交
const handleRegister = () => {
  const { username, phone, code, password, confirmPassword } = registerForm.value

  if (!username.trim()) return ElMessage.error('请输入用户名')
  if (!/^1[3-9]\d{9}$/.test(phone)) return ElMessage.error('请输入正确的手机号')
  if (code !== '123456') return ElMessage.error('验证码错误')
  if (password.length < 6 || password.length > 16) return ElMessage.error('密码长度为6-16位')
  if (password !== confirmPassword) return ElMessage.error('两次输入的密码不一致')

  // 读取已注册用户，避免重复
  const userList = JSON.parse(localStorage.getItem('userList') || '[]')
  const isExist = userList.some(u => u.phone === phone || u.username === username)
  if (isExist) return ElMessage.error('该手机号或用户名已被注册')

  // 保存用户信息
  userList.push({ username, phone, password })
  localStorage.setItem('userList', JSON.stringify(userList))

  ElMessage.success('注册成功，请登录')
  router.push('/login')
}
</script>

<style scoped>
.register-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  /* 同款背景图 + 遮罩 */
  background: linear-gradient(rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.35)),
              url('../../assets/images/charging-bg.jpg') no-repeat center center;
  background-size: cover;
}
.register-card {
  width: 520px;
  padding: 30px 40px;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}
.title {
  text-align: center;
  margin-bottom: 25px;
  color: #409eff;
  font-size: 22px;
  font-weight: 600;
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
</style>
