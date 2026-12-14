<template>
  <view class="login-page">
    <NavBar title="管理员登录" />
    <view class="brand">
      <view class="brand-title">管理后台</view>
      <view class="brand-sub">共享充电桩预约调度系统 · 运营管理端</view>
    </view>
    <view class="card">
      <view class="field">
        <input class="input" v-model="form.username" placeholder="管理员账号" placeholder-class="ph" />
      </view>
      <view class="field">
        <input class="input" v-model="form.password" password placeholder="登录密码" placeholder-class="ph" />
      </view>
      <button class="btn-primary" :loading="loading" @click="login">登 录</button>
    </view>
    <view class="footer-link" @click="goUser">返回用户端登录</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { adminApi } from '../../api'
import { setAdminToken } from '../../utils/auth'

const form = ref({ username: '', password: '' })
const loading = ref(false)

const login = async () => {
  if (!form.value.username || !form.value.password) return uni.showToast({ title: '请输入账号和密码', icon: 'none' })
  loading.value = true
  try {
    const res = await adminApi.login(form.value.username, form.value.password)
    if (res.code === 200) {
      uni.removeStorageSync('userPhone')
      uni.removeStorageSync('userName')
      setAdminToken(res.data.token)
      uni.setStorageSync('adminName', res.data.username)
      uni.showToast({ title: '登录成功', icon: 'success' })
      setTimeout(() => uni.redirectTo({ url: '/pages/admin/dashboard' }), 800)
    }
  } finally { loading.value = false }
}

const goUser = () => uni.redirectTo({ url: '/pages/login/login' })
</script>

<style scoped>
.login-page { min-height: 100vh; padding: 0 48rpx 80rpx; box-sizing: border-box; }
.brand { text-align: center; margin-bottom: 56rpx; }
.brand-title { font-size: 40rpx; font-weight: 700; color: #0ea77b; }
.brand-sub { margin-top: 16rpx; color: #6b7280; font-size: 26rpx; }
.card { background: #fff; border-radius: 24rpx; padding: 40rpx 32rpx; box-shadow: 0 8rpx 30rpx rgba(14,167,123,0.12); }
.input { background: #f5f7fa; border-radius: 14rpx; padding: 24rpx; font-size: 28rpx; }
.ph { color: #9ca3af; }
.field { margin-bottom: 28rpx; }
.btn-primary { margin-top: 16rpx; height: 88rpx; line-height: 88rpx; }
.footer-link { text-align: center; margin-top: 36rpx; color: #6b7280; font-size: 26rpx; }
</style>
