<template>
  <view class="profile-page">
    <!-- 顶部账号横幅 -->
    <view class="banner" @click="goEdit">
      <view class="avatar" @click.stop="pickAvatar">
        <image v-if="user.avatar" class="avatar-img" :src="avatarUrl(user.avatar)" mode="aspectFill" />
        <text v-else>{{ (user.nickname || 'U').slice(0, 1) }}</text>
      </view>
      <view class="banner-info">
        <view class="banner-name">{{ user.nickname || '充电用户' }}</view>
        <view class="banner-sub">{{ maskPhone(user.phone) }} · {{ user.username || '' }}</view>
      </view>
      <view class="banner-wallet">
        <view class="wallet-item">
          <view class="wallet-label">余额</view>
          <view class="wallet-val">￥{{ Number(user.balance || 0).toFixed(2) }}</view>
        </view>
        <view class="wallet-item">
          <view class="wallet-label">积分</view>
          <view class="wallet-val green">{{ user.carbonPoints || 0 }}</view>
        </view>
      </view>
    </view>

    <!-- 常用功能 -->
    <view class="card">
      <view class="menu-row" @click="goRecharge">
        <text class="menu-icon">💰</text><text class="menu-name">充值记录</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goPoints">
        <text class="menu-icon">🎁</text><text class="menu-name">积分兑换</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goRecord">
        <text class="menu-icon">🧾</text><text class="menu-name">充电记录</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goFault">
        <text class="menu-icon">🔧</text><text class="menu-name">故障报修</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goFavorite">
        <text class="menu-icon">⭐</text><text class="menu-name">我的收藏</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goNotice">
        <text class="menu-icon">🔔</text><text class="menu-name">站内通知</text><text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 账号与安全 -->
    <view class="card">
      <view class="menu-row" @click="editDialog = true">
        <text class="menu-icon">👤</text><text class="menu-name">编辑资料</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="openPhone">
        <text class="menu-icon">📱</text><text class="menu-name">更换手机号</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="pwdDialog = true">
        <text class="menu-icon">🔑</text><text class="menu-name">修改密码</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goSupport">
        <text class="menu-icon">💬</text><text class="menu-name">在线客服</text><text class="menu-arrow">›</text>
      </view>
      <view class="menu-row" @click="goApiConfig">
        <text class="menu-icon">🌐</text><text class="menu-name">接口地址设置</text><text class="menu-arrow">›</text>
      </view>
    </view>

    <button class="btn-danger logout" @click="logout">退出登录</button>

    <!-- 编辑资料弹层 -->
    <view v-if="editDialog" class="overlay" @click="editDialog = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">编辑资料</view>
        <view class="avatar-row" @click="pickAvatar">
          <view class="dialog-avatar">
            <image v-if="user.avatar" class="avatar-img" :src="avatarUrl(user.avatar)" mode="aspectFill" />
            <text v-else>{{ (user.nickname || 'U').slice(0, 1) }}</text>
          </view>
          <view class="avatar-tip">
            <view class="avatar-tip-title">点击更换头像</view>
            <view class="avatar-tip-sub">选择一张图片作为你的头像</view>
          </view>
          <text class="menu-arrow">›</text>
        </view>
        <view class="field">
          <view class="label">昵称</view>
          <input class="input" v-model="form.nickname" maxlength="20" placeholder="请输入昵称" placeholder-class="ph" />
        </view>
        <view class="dialog-ops">
          <button class="btn-plain" @click="editDialog = false">取消</button>
          <button class="btn-primary" :loading="saving" @click="saveProfile">保存昵称</button>
        </view>
      </view>
    </view>

    <!-- 更换手机号弹层 -->
    <view v-if="phoneDialog" class="overlay" @click="phoneDialog = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">更换登录手机号</view>
        <view class="field">
          <view class="label">新手机号</view>
          <input class="input" v-model="phoneForm.phone" type="number" maxlength="11" placeholder="请输入新手机号" placeholder-class="ph" />
        </view>
        <view class="field code-field">
          <input class="input" v-model="phoneForm.code" type="number" maxlength="6" placeholder="6 位验证码" placeholder-class="ph" />
          <button class="btn-plain btn-sm" :disabled="countdown > 0" @click="sendPhoneCode">
            {{ countdown > 0 ? countdown + 's' : '获取验证码' }}
          </button>
        </view>
        <view class="dialog-ops">
          <button class="btn-plain" @click="phoneDialog = false">取消</button>
          <button class="btn-primary" :loading="phoneSaving" @click="submitPhone">确认更换</button>
        </view>
      </view>
    </view>

    <!-- 修改密码弹层 -->
    <view v-if="pwdDialog" class="overlay" @click="pwdDialog = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">重置登录密码</view>
        <view class="field">
          <view class="label">原密码</view>
          <input class="input" v-model="pwdForm.oldPassword" password placeholder="未设置过密码可留空" placeholder-class="ph" />
        </view>
        <view class="field">
          <view class="label">新密码</view>
          <input class="input" v-model="pwdForm.newPassword" password placeholder="至少 6 位" placeholder-class="ph" />
        </view>
        <view class="field">
          <view class="label">确认新密码</view>
          <input class="input" v-model="pwdForm.confirm" password placeholder="再次输入新密码" placeholder-class="ph" />
        </view>
        <view class="dialog-ops">
          <button class="btn-plain" @click="pwdDialog = false">取消</button>
          <button class="btn-primary" :loading="pwdSaving" @click="submitPwd">确认重置</button>
        </view>
      </view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { userApi } from '../../api'
import { setUserPhone, clearAuth } from '../../utils/auth'
import { apiUrl } from '../../config'

const user = ref({})
const form = ref({ nickname: '' })
const saving = ref(false)

const editDialog = ref(false)
const phoneDialog = ref(false)
const phoneSaving = ref(false)
const countdown = ref(0)
const phoneForm = ref({ phone: '', code: '' })

const pwdDialog = ref(false)
const pwdSaving = ref(false)
const pwdForm = ref({ oldPassword: '', newPassword: '', confirm: '' })

const maskPhone = (p) => (p ? p.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2') : '-')

const goEdit = () => {
  form.value = { nickname: user.value.nickname || '' }
  editDialog.value = true
}

const load = async () => {
  try {
    const res = await userApi.info()
    if (res.code === 200) user.value = res.data
  } catch (e) { /* 静默 */ }
}

const avatarUrl = (u) => (u && u.startsWith('http') ? u : apiUrl(u))
const pickAvatar = () => {
  uni.chooseImage({
    count: 1, sizeType: ['compressed'],
    success: (e) => {
      const path = e.tempFilePaths[0]
      uni.uploadFile({
        url: apiUrl('/user/avatar'),
        filePath: path, name: 'file',
        header: { Authorization: uni.getStorageSync('userPhone') },
        success: (r) => {
          try {
            const d = JSON.parse(r.data)
            if (d.code === 200) { user.value.avatar = d.data.avatar; uni.showToast({ title: '头像已更新', icon: 'success' }) }
            else uni.showToast({ title: d.msg || '上传失败', icon: 'none' })
          } catch (err) { uni.showToast({ title: '上传失败', icon: 'none' }) }
        },
      })
    },
  })
}

const saveProfile = async () => {
  if (!form.value.nickname.trim()) return uni.showToast({ title: '请输入昵称', icon: 'none' })
  saving.value = true
  try {
    // 只提交昵称，单独修改，不影响手机号等其它字段
    const res = await userApi.updateInfo({ nickname: form.value.nickname.trim() })
    if (res.code === 200) {
      uni.showToast({ title: '昵称已更新', icon: 'success' })
      editDialog.value = false
      load()
    }
  } finally { saving.value = false }
}

const openPhone = () => { phoneForm.value = { phone: '', code: '' }; phoneDialog.value = true }
const sendPhoneCode = async () => {
  if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone)) return uni.showToast({ title: '请先输入正确的新手机号', icon: 'none' })
  const res = await userApi.sendCode(phoneForm.value.phone)
  if (res.code === 200) {
    uni.showToast({ title: '验证码已发送（测试码 123456）', icon: 'none' })
    countdown.value = 60
    const timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) clearInterval(timer)
    }, 1000)
  }
}
const submitPhone = async () => {
  if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone)) return uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
  if (!phoneForm.value.code) return uni.showToast({ title: '请输入验证码', icon: 'none' })
  phoneSaving.value = true
  try {
    const res = await userApi.changePhone({ phone: phoneForm.value.phone, code: phoneForm.value.code })
    if (res.code === 200) {
      setUserPhone(phoneForm.value.phone)
      uni.setStorageSync('userPhone', phoneForm.value.phone)
      uni.showToast({ title: '手机号已更换', icon: 'success' })
      phoneDialog.value = false
      load()
    }
  } finally { phoneSaving.value = false }
}

const submitPwd = async () => {
  if (!pwdForm.value.newPassword) return uni.showToast({ title: '请输入新密码', icon: 'none' })
  if (pwdForm.value.newPassword.length < 6) return uni.showToast({ title: '新密码至少 6 位', icon: 'none' })
  if (pwdForm.value.newPassword !== pwdForm.value.confirm) return uni.showToast({ title: '两次新密码不一致', icon: 'none' })
  pwdSaving.value = true
  try {
    const res = await userApi.changePassword({ oldPassword: pwdForm.value.oldPassword, newPassword: pwdForm.value.newPassword })
    if (res.code === 200) {
      uni.showToast({ title: '密码已重置', icon: 'success' })
      pwdDialog.value = false
      pwdForm.value = { oldPassword: '', newPassword: '', confirm: '' }
    }
  } finally { pwdSaving.value = false }
}

const goRecharge = () => uni.navigateTo({ url: '/pages/recharge/index' })
const goPoints = () => uni.navigateTo({ url: '/pages/points/index' })
const goRecord = () => uni.navigateTo({ url: '/pages/record/index' })
const goFault = () => uni.navigateTo({ url: '/pages/fault/index' })
const goFavorite = () => uni.navigateTo({ url: '/pages/favorite/index' })
const goNotice = () => uni.navigateTo({ url: '/pages/notice/index' })
const goSupport = () => uni.navigateTo({ url: '/pages/support/index' })
const goApiConfig = () => uni.navigateTo({ url: '/pages/settings/api' })

const logout = () => {
  uni.showModal({
    title: '退出登录', content: '退出后需要重新登录才能预约充电', confirmText: '退出', confirmColor: '#f56c6c',
    success: (r) => {
      if (!r.confirm) return
      clearAuth()
      uni.removeStorageSync('userName')
      uni.reLaunch({ url: '/pages/login/login' })
    },
  })
}

onShow(() => {
  if (!uni.getStorageSync('userPhone')) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  load()
})
</script>

<style scoped>
.profile-page { padding: 24rpx; }
.banner {
  display: flex; align-items: center; gap: 20rpx;
  background: linear-gradient(135deg, #0b3d33 0%, #0d9469 60%, #0891b2 100%);
  border-radius: 24rpx; padding: 32rpx 28rpx; color: #fff; margin-bottom: 24rpx;
}
.avatar { width: 88rpx; height: 88rpx; border-radius: 50%; background: rgba(255,255,255,0.25); display: flex; align-items: center; justify-content: center; font-size: 34rpx; font-weight: 700; overflow: hidden; }
.avatar-img { width: 100%; height: 100%; border-radius: 50%; }
.banner-info { flex: 1; }
.banner-name { font-size: 32rpx; font-weight: 600; }
.banner-sub { font-size: 24rpx; opacity: 0.85; margin-top: 8rpx; }
.banner-wallet { display: flex; gap: 32rpx; }
.wallet-label { font-size: 22rpx; opacity: 0.85; }
.wallet-val { font-size: 30rpx; font-weight: 700; margin-top: 6rpx; }
.wallet-val.green { color: #d4ffd9; }
.card { padding: 8rpx 28rpx; margin-bottom: 24rpx; }
.menu-row { display: flex; align-items: center; gap: 20rpx; padding: 28rpx 0; border-bottom: 1rpx solid #eceef2; }
.menu-row:last-child { border-bottom: none; }
.menu-icon { font-size: 32rpx; }
.menu-name { flex: 1; font-size: 28rpx; color: #111827; }
.menu-arrow { color: #c0c4cc; font-size: 36rpx; }
.logout { margin-top: 16rpx; }
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.code-field { display: flex; gap: 16rpx; align-items: center; }
.code-field .input { flex: 1; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 82%; background: #fff; border-radius: 24rpx; padding: 32rpx; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 24rpx; }
.avatar-row { display: flex; align-items: center; gap: 20rpx; padding: 16rpx; background: #f7f9fc; border-radius: 16rpx; margin-bottom: 24rpx; }
.dialog-avatar { width: 96rpx; height: 96rpx; border-radius: 50%; background: #0ea77b; display: flex; align-items: center; justify-content: center; font-size: 34rpx; font-weight: 700; color: #fff; overflow: hidden; flex-shrink: 0; }
.avatar-tip { flex: 1; }
.avatar-tip-title { font-size: 28rpx; color: #111827; }
.avatar-tip-sub { font-size: 22rpx; color: #9ca3af; margin-top: 6rpx; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
