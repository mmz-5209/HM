<template>
  <view>
    <NavBar title="充值记录" />
    <view class="page-pad">
    <view class="summary">
      <view class="sum-card">
        <view class="sum-label">当前余额</view>
        <view class="sum-val green">￥{{ balance }}</view>
      </view>
      <view class="sum-card">
        <view class="sum-label">累计充值</view>
        <view class="sum-val">￥{{ totalRecharge }}</view>
      </view>
      <view class="sum-card">
        <view class="sum-label">充值笔数</view>
        <view class="sum-val">{{ count }}</view>
      </view>
    </view>

    <!-- 充值操作 -->
    <view class="card">
      <view class="card-title">账户充值（演示模拟支付）</view>
      <view class="amount-grid">
        <view v-for="a in amounts" :key="a" class="amount-item" :class="{ active: form.amount === a }"
          @click="form.amount = a">
          <view class="amount-val">￥{{ a }}</view>
        </view>
      </view>
      <view class="field" style="margin-top:20rpx">
        <input class="input" type="number" v-model="form.amount" placeholder="自定义金额（元）" placeholder-class="ph" />
      </view>
      <view class="chip-row">
        <view v-for="p in ['微信支付', '支付宝']" :key="p" class="chip" :class="{ active: form.payType === p }"
          @click="form.payType = p">{{ p }}</view>
      </view>
      <button class="btn-primary" :loading="recharging" @click="doRecharge">确认充值 ￥{{ form.amount }}</button>
    </view>

    <!-- 充值流水 -->
    <view class="card">
      <view class="card-title">充值流水</view>
      <view v-for="r in records" :key="r.id" class="row">
        <view>
          <view class="row-value">{{ r.payType }}</view>
          <view class="row-label" style="margin-top:6rpx">{{ r.createTime }}</view>
        </view>
        <view class="flow-right">
          <text class="money">+￥{{ r.amount }}</text>
          <text class="tag" :class="r.status === 'ok' ? 'tag-green' : 'tag-red'">{{ r.status === 'ok' ? '成功' : '失败' }}</text>
        </view>
      </view>
      <view v-if="records.length === 0" class="empty">还没有充值记录</view>
    </view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { userApi } from '../../api'

const balance = ref('0.00')
const totalRecharge = ref('0.00')
const count = ref(0)
const records = ref([])
const amounts = [50, 100, 200, 500]
const form = ref({ amount: 100, payType: '微信支付' })
const recharging = ref(false)

const load = async () => {
  try {
    const res = await userApi.recharges()
    if (res.code === 200) {
      balance.value = res.data.balance
      totalRecharge.value = res.data.totalRecharge
      count.value = res.data.count
      records.value = res.data.records || []
    }
  } catch (e) { /* 静默 */ }
}

const doRecharge = async () => {
  const amount = Number(form.value.amount)
  if (!amount || amount < 1) return uni.showToast({ title: '充值金额至少 1 元', icon: 'none' })
  recharging.value = true
  try {
    const res = await userApi.recharge(amount, form.value.payType)
    if (res.code === 200) {
      uni.showToast({ title: `充值成功，余额 ￥${res.data.balance}`, icon: 'success' })
      await load()
    }
  } finally { recharging.value = false }
}

onShow(load)
</script>

<style scoped>
.summary { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16rpx; margin-bottom: 24rpx; }
.sum-card { background: #fff; border-radius: 20rpx; padding: 24rpx 16rpx; text-align: center; }
.sum-label { font-size: 22rpx; color: #6b7280; }
.sum-val { font-size: 30rpx; font-weight: 700; color: #111827; margin-top: 8rpx; }
.sum-val.green { color: #67c23a; }
.amount-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16rpx; }
.amount-item { border: 1rpx solid #eceef2; border-radius: 16rpx; padding: 20rpx 0; text-align: center; background: #f8fafc; }
.amount-item.active { border-color: #0ea77b; background: rgba(14, 167, 123, 0.1); }
.amount-val { font-size: 28rpx; font-weight: 700; color: #111827; }
.chip-row { display: flex; gap: 16rpx; margin: 20rpx 0; }
.chip { padding: 12rpx 28rpx; background: #f5f7fa; border-radius: 12rpx; font-size: 26rpx; color: #6b7280; }
.chip.active { background: #e8f7f2; color: #0ea77b; border: 1rpx solid #0ea77b; }
.flow-right { display: flex; flex-direction: column; align-items: flex-end; gap: 8rpx; }
.money { color: #67c23a; font-weight: 600; }
</style>
