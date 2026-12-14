<template>
  <view>
    <NavBar title="规则配置" />
    <view class="page-pad">
    <view class="card">
      <view class="card-title">预约与到店规则</view>
      <view class="field">
        <view class="label">到站缓冲时间（分钟）</view>
        <input class="input" type="number" v-model="form.arriveBuffer" />
      </view>
      <view class="field">
        <view class="label">到站超时时间（分钟）</view>
        <input class="input" type="number" v-model="form.arriveTimeout" />
      </view>
      <view class="field">
        <view class="label">离站缓冲时间（分钟）</view>
        <input class="input" type="number" v-model="form.leaveBuffer" />
      </view>
      <view class="field">
        <view class="label">最短充电时长（分钟）</view>
        <input class="input" type="number" v-model="form.minChargeDuration" />
      </view>
      <view class="field">
        <view class="label">超时占位费（元/小时）</view>
        <input class="input" type="digit" v-model="form.overtimeFee" />
      </view>
      <view class="field-row">
        <view class="label">是否允许退款</view>
        <switch :checked="form.refundEnable" @change="form.refundEnable = $event.detail.checked" color="#0ea77b" />
      </view>
      <view class="field">
        <view class="label">取消预约违约金（%）</view>
        <input class="input" type="number" v-model="form.cancelPenalty" />
      </view>
    </view>
    <button class="btn-primary" :loading="saving" @click="save">保存规则</button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'

const form = ref({
  arriveBuffer: 15, arriveTimeout: 30, leaveBuffer: 10, minChargeDuration: 10,
  overtimeFee: 2.0, refundEnable: true, cancelPenalty: 20,
})
const saving = ref(false)

const load = async () => {
  try {
    const res = await adminApi.getRule()
    if (res.code === 200) form.value = { ...form.value, ...res.data }
  } catch (e) { /* 静默 */ }
}

const save = async () => {
  saving.value = true
  try {
    const res = await adminApi.saveRule(form.value)
    if (res.code === 200) uni.showToast({ title: '规则已保存，实时生效', icon: 'success' })
  } finally { saving.value = false }
}

onMounted(load)
</script>

<style scoped>
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.field { margin-bottom: 28rpx; }
.field-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 28rpx; }
.field-row .label { margin-bottom: 0; }
</style>
