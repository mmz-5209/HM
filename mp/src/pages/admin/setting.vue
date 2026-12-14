<template>
  <view>
    <NavBar title="系统设置" />
    <view class="page-pad">
    <view class="card">
      <view class="card-title">基础信息</view>
      <view class="field">
        <view class="label">系统名称</view>
        <input class="input" v-model="form.systemName" />
      </view>
      <view class="field">
        <view class="label">客服电话</view>
        <input class="input" v-model="form.servicePhone" />
      </view>
      <view class="field-row">
        <view class="field half">
          <view class="label">默认单价（元/度）</view>
          <input class="input" type="digit" v-model="form.defaultPrice" />
        </view>
        <view class="field half">
          <view class="label">超时时间（分钟）</view>
          <input class="input" type="number" v-model="form.timeoutMinute" />
        </view>
      </view>
    </view>

    <view class="card">
      <view class="card-title">通知与开关</view>
      <view class="field-row switch-row">
        <view><view class="switch-name">开放注册</view><view class="switch-desc">允许新用户注册账号</view></view>
        <switch :checked="form.enableRegister" @change="form.enableRegister = $event.detail.checked" color="#0ea77b" />
      </view>
      <view class="field-row switch-row">
        <view><view class="switch-name">订单通知</view><view class="switch-desc">订单状态变更推送通知</view></view>
        <switch :checked="form.orderNotice" @change="form.orderNotice = $event.detail.checked" color="#0ea77b" />
      </view>
      <view class="field-row switch-row">
        <view><view class="switch-name">工单通知</view><view class="switch-desc">故障报修处理进度通知</view></view>
        <switch :checked="form.faultNotice" @change="form.faultNotice = $event.detail.checked" color="#0ea77b" />
      </view>
      <view class="field-row switch-row">
        <view><view class="switch-name">余额通知</view><view class="switch-desc">余额变动提醒</view></view>
        <switch :checked="form.balanceNotice" @change="form.balanceNotice = $event.detail.checked" color="#0ea77b" />
      </view>
    </view>

    <button class="btn-primary" :loading="saving" @click="save">保存设置</button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'

const form = ref({
  systemName: '', servicePhone: '', defaultPrice: 1.2, timeoutMinute: 30,
  enableRegister: true, orderNotice: true, faultNotice: true, balanceNotice: true,
})
const saving = ref(false)

const load = async () => {
  try {
    const res = await adminApi.getSetting()
    if (res.code === 200) form.value = { ...form.value, ...res.data }
  } catch (e) { /* 静默 */ }
}

const save = async () => {
  saving.value = true
  try {
    const res = await adminApi.saveSetting(form.value)
    if (res.code === 200) uni.showToast({ title: '设置已保存', icon: 'success' })
  } finally { saving.value = false }
}

onMounted(load)
</script>

<style scoped>
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.field { margin-bottom: 28rpx; }
.field-row { display: flex; gap: 16rpx; }
.field.half { flex: 1; }
.switch-row { justify-content: space-between; align-items: center; padding: 20rpx 0; border-bottom: 1rpx solid #eceef2; }
.switch-row:last-child { border-bottom: none; }
.switch-name { font-size: 28rpx; color: #111827; font-weight: 500; }
.switch-desc { font-size: 22rpx; color: #9ca3af; margin-top: 6rpx; }
</style>
