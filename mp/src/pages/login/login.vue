<template>
  <view class="login-page">
    <view class="brand">
      <view class="brand-title">共享充电桩预约调度系统</view>
      <view class="brand-sub">绿色出行 · 便捷充电</view>
    </view>

    <view class="card">
      <view class="tabs">
        <view class="tab" :class="{ active: tab === 'account' }" @click="tab = 'account'">账号密码登录</view>
        <view class="tab" :class="{ active: tab === 'sms' }" @click="tab = 'sms'">短信验证码登录</view>
      </view>

      <!-- 账号密码登录 -->
      <view v-if="tab === 'account'" class="form">
        <view class="field">
          <input class="input" v-model="accountForm.username" placeholder="请输入用户名" placeholder-class="ph" />
        </view>
        <view class="field">
          <input class="input" v-model="accountForm.password" password placeholder="请输入密码" placeholder-class="ph" />
        </view>
        <button class="btn-primary" :loading="loading" @click="loginByAccount">登 录</button>
      </view>

      <!-- 短信验证码登录 -->
      <view v-else class="form">
        <view class="field">
          <input class="input" v-model="smsForm.phone" type="number" maxlength="11" placeholder="请输入手机号" placeholder-class="ph" />
        </view>
        <view class="field code-field">
          <input class="input" v-model="smsForm.code" type="number" maxlength="6" placeholder="请输入6位验证码" placeholder-class="ph" />
          <button class="btn-code" :disabled="countdown > 0" @click="sendCode">
            {{ countdown > 0 ? countdown + 's后重发' : '获取验证码' }}
          </button>
        </view>
        <button class="btn-primary" :loading="loading" @click="loginBySms">登 录</button>
      </view>
    </view>

    <view class="footer-link">
      还没有账号？<text class="link" @click="goRegister">立即注册</text>
    </view>
    <view class="admin-entry" @click="goAdmin">管理员入口</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { userApi } from '../../api'
import { setUserPhone } from '../../utils/auth'

const tab = ref('account')
const loading = ref(false)
const countdown = ref(0)

const accountForm = ref({ username: '', password: '' })
const smsForm = ref({ phone: '', code: '' })

const goRegister = () => uni.navigateTo({ url: '/pages/register/register' })
const goAdmin = () => uni.navigateTo({ url: '/pages/admin/login' })

const sendCode = async () => {
  if (!/^1[3-9]\d{9}$/.test(smsForm.value.phone)) {
    return uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
  }
  const res = await userApi.sendCode(smsForm.value.phone)
  if (res.code === 200) {
    uni.showToast({ title: '验证码已发送（测试码 123456）', icon: 'none' })
    countdown.value = 60
    const timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) clearInterval(timer)
    }, 1000)
  }
}

const afterLogin = (data) => {
  uni.removeStorageSync('adminToken')
  uni.removeStorageSync('adminName')
  setUserPhone(data.phone)
  uni.setStorageSync('userName', data.user.nickname || data.user.username || '充电用户')
  // 先跳转，toast 用短时长，避免停留感
  uni.switchTab({ url: '/pages/home/home' })
  uni.showToast({ title: '登录成功', icon: 'success', duration: 800 })
}

const loginByAccount = async () => {
  if (!accountForm.value.username || !accountForm.value.password) {
    return uni.showToast({ title: '请输入用户名和密码', icon: 'none' })
  }
  loading.value = true
  try {
    const res = await userApi.loginByAccount(accountForm.value.username, accountForm.value.password)
    if (res.code === 200) afterLogin(res.data)
  } finally {
    loading.value = false
  }
}

const loginBySms = async () => {
  if (!/^1[3-9]\d{9}$/.test(smsForm.value.phone)) {
    return uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
  }
  if (!smsForm.value.code) {
    return uni.showToast({ title: '请输入验证码', icon: 'none' })
  }
  loading.value = true
  try {
    const res = await userApi.login(smsForm.value.phone, smsForm.value.code)
    if (res.code === 200) afterLogin(res.data)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  padding: 80rpx 48rpx;
  box-sizing: border-box;
}
.brand { text-align: center; margin-bottom: 56rpx; }
.brand-title { font-size: 40rpx; font-weight: 700; color: #0ea77b; letter-spacing: 1rpx; }
.brand-sub { margin-top: 16rpx; color: #6b7280; font-size: 26rpx; }
.card {
  background: #fff;
  border-radius: 24rpx;
  padding: 40rpx 32rpx;
  box-shadow: 0 8rpx 30rpx rgba(14, 167, 123, 0.12);
}
.tabs { display: flex; margin-bottom: 32rpx; border-bottom: 1rpx solid #eceef2; }
.tab {
  flex: 1; text-align: center; padding-bottom: 20rpx; font-size: 28rpx; color: #6b7280;
}
.tab.active { color: #0ea77b; font-weight: 600; border-bottom: 4rpx solid #0ea77b; }
.field { margin-bottom: 28rpx; }
.input {
  background: #f5f7fa; border-radius: 14rpx; padding: 24rpx 24rpx; font-size: 28rpx;
}
.ph { color: #9ca3af; }
.code-field { display: flex; gap: 16rpx; }
.code-field .input { flex: 1; }
.btn-code {
  width: 200rpx; background: #e8f7f2; color: #0ea77b; font-size: 26rpx; border-radius: 14rpx;
  padding: 0; margin: 0;
}
.btn-code[disabled] { color: #9ca3af; background: #f2f3f5; }
.btn-primary {
  margin-top: 16rpx; background: #0ea77b; color: #fff; border-radius: 14rpx;
  font-size: 30rpx; height: 88rpx; line-height: 88rpx;
}
.footer-link { text-align: center; margin-top: 36rpx; color: #6b7280; font-size: 26rpx; }
.link { color: #0ea77b; }
.admin-entry { text-align: center; margin-top: 24rpx; color: #9ca3af; font-size: 26rpx; }
</style>
