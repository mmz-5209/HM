<template>
  <view>
    <NavBar title="积分兑换" />
    <view class="page-pad">
    <!-- 概览 -->
    <view class="overview">
      <view class="ov-item">
        <view class="ov-label">碳积分</view>
        <view class="ov-value">{{ data.carbonPoints || 0 }}</view>
      </view>
      <view class="ov-item">
        <view class="ov-label">账户余额</view>
        <view class="ov-value">￥{{ Number(data.balance || 0).toFixed(2) }}</view>
      </view>
    </view>

    <!-- 兑换目录 -->
    <view class="card">
      <view class="card-title">可兑换权益</view>
      <view v-for="it in items" :key="it.code" class="item">
        <view class="item-main">
          <view class="item-name">{{ it.name }}</view>
          <view class="item-desc">{{ it.desc }}</view>
          <view class="item-reward">奖励：{{ it.rewardValue }}</view>
        </view>
        <view class="item-side">
          <view class="item-cost">{{ it.cost }} 积分</view>
          <button class="btn-primary btn-sm" :disabled="!it.enough" @click="exchange(it)">兑换</button>
        </view>
      </view>
    </view>

    <!-- 兑换记录 -->
    <view class="card">
      <view class="card-title">兑换记录</view>
      <view v-for="r in records" :key="r.id" class="row">
        <view>
          <view class="row-value">{{ r.itemName }}</view>
          <view class="row-label" style="margin-top:6rpx">{{ r.createTime }}</view>
        </view>
        <view class="row-right">-{{ r.costPoints }} 积分 · {{ r.rewardValue }}</view>
      </view>
      <view v-if="records.length === 0" class="empty">暂无兑换记录</view>
    </view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { userApi } from '../../api'

const data = ref({})
const items = ref([])
const records = ref([])

const load = async () => {
  try {
    const res = await userApi.points()
    if (res.code === 200) {
      data.value = res.data
      items.value = res.data.items || []
      records.value = res.data.records || []
    }
  } catch (e) { /* 静默 */ }
}

const exchange = async (it) => {
  const res = await userApi.exchange(it.code)
  if (res.code === 200) {
    uni.showToast({ title: `已兑换：${it.name}`, icon: 'success' })
    load()
  }
}

onShow(load)
</script>

<style scoped>
.overview { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16rpx; margin-bottom: 24rpx; }
.ov-item { background: linear-gradient(135deg, #0b3d33, #0d9469); border-radius: 20rpx; padding: 32rpx; color: #fff; }
.ov-label { font-size: 24rpx; opacity: 0.85; }
.ov-value { font-size: 40rpx; font-weight: 700; margin-top: 12rpx; }
.item { display: flex; justify-content: space-between; padding: 24rpx 0; border-bottom: 1rpx solid #eceef2; }
.item:last-child { border-bottom: none; }
.item-main { flex: 1; }
.item-name { font-size: 28rpx; font-weight: 600; color: #111827; }
.item-desc { font-size: 22rpx; color: #9ca3af; margin: 8rpx 0; }
.item-reward { font-size: 24rpx; color: #0ea77b; }
.item-side { text-align: right; }
.item-cost { font-size: 24rpx; color: #6b7280; margin-bottom: 12rpx; }
.row-right { font-size: 24rpx; color: #6b7280; }
</style>
