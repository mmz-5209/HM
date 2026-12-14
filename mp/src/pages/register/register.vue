<template>
  <view class="register-page">
    <NavBar title="注册" />
    <view class="card">
      <view class="title">用户注册</view>

      <view class="field">
        <input class="input" v-model="form.username" placeholder="请设置用户名" placeholder-class="ph" />
      </view>
      <view class="field">
        <input class="input" v-model="form.phone" type="number" maxlength="11" placeholder="请输入手机号" placeholder-class="ph" />
      </view>
      <view class="field code-field">
        <input class="input" v-model="form.code" type="number" maxlength="6" placeholder="请输入6位验证码" placeholder-class="ph" />
        <button class="btn-code" :disabled="countdown > 0" @click="sendCode">
          {{ countdown > 0 ? countdown + 's后重发' : '获取验证码' }}
        </button>
      </view>
      <view class="field">
        <input class="input" v-model="form.password" password placeholder="请设置6-16位密码" placeholder-class="ph" />
      </view>
      <view class="field">
        <input class="input" v-model="form.confirmPassword" password placeholder="请再次输入密码" placeholder-class="ph" />
      </view>

      <button class="btn-primary" :loading="loading" @click="handleRegister">注 册</button>
    </view>

    <view class="footer-link">
      已有账号？<text class="link" @click="goLogin">立即登录</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { userApi } from '../../api'

const countdown = ref(0)
const loading = ref(false)
const form = ref({ username: '', phone: '', code: '', password: '', confirmPassword: '' })

const goLogin = () => uni.navigateBack()

const sendCode = async () => {
  if (!/^1[3-9]\d{9}$/.test(form.value.phone)) {
    return uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
  }
  const res = await userApi.sendCode(form.value.phone)
  if (res.code === 200) {
    uni.showToast({ title: '验证码已发送（测试码 123456）', icon: 'none' })
    countdown.value = 60
    const timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) clearInterval(timer)
    }, 1000)
  }
}

const handleRegister = async () => {
  const { username, phone, code, password, confirmPassword } = form.value
  if (!username.trim()) return uni.showToast({ title: '请输入用户名', icon: 'none' })
  if (!/^1[3-9]\d{9}$/.test(phone)) return uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
  if (!code) return uni.showToast({ title: '请输入验证码', icon: 'none' })
  if (password.length < 6 || password.length > 16) return uni.showToast({ title: '密码长度为6-16位', icon: 'none' })
  if (password !== confirmPassword) return uni.showToast({ title: '两次输入的密码不一致', icon: 'none' })

  loading.value = true
  try {
    const res = await userApi.register({ username, phone, code, password })
    if (res.code === 200) {
      uni.showToast({ title: '注册成功，请登录', icon: 'success' })
      setTimeout(() => uni.navigateBack(), 800)
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page { min-height: 100vh; padding: 0 48rpx 60rpx; box-sizing: border-box; }
.card {
  background: #fff; border-radius: 24rpx; padding: 40rpx 32rpx;
  box-shadow: 0 8rpx 30rpx rgba(14, 167, 123, 0.12);
}
.title { text-align: center; font-size: 34rpx; font-weight: 700; color: #111827; margin-bottom: 32rpx; }
.field { margin-bottom: 28rpx; }
.input { background: #f5f7fa; border-radius: 14rpx; padding: 24rpx; font-size: 28rpx; }
.ph { color: #9ca3af; }
.code-field { display: flex; gap: 16rpx; }
.code-field .input { flex: 1; }
.btn-code { width: 200rpx; background: #e8f7f2; color: #0ea77b; font-size: 26rpx; border-radius: 14rpx; padding: 0; margin: 0; }
.btn-code[disabled] { color: #9ca3af; background: #f2f3f5; }
.btn-primary { margin-top: 16rpx; background: #0ea77b; color: #fff; border-radius: 14rpx; font-size: 30rpx; height: 88rpx; line-height: 88rpx; }
.footer-link { text-align: center; margin-top: 36rpx; color: #6b7280; font-size: 26rpx; }
.link { color: #0ea77b; }
</style>
