<template>
  <view>
    <NavBar title="充电记录" />
    <view class="page-pad">
    <view class="summary">
      <view class="sum-card">
        <view class="sum-label">充电次数</view>
        <view class="sum-val">{{ records.length }}</view>
      </view>
      <view class="sum-card">
        <view class="sum-label">累计花费</view>
        <view class="sum-val red">￥{{ totalCost }}</view>
      </view>
      <view class="sum-card">
        <view class="sum-label">获得积分</view>
        <view class="sum-val green">{{ totalPoints }}</view>
      </view>
    </view>

    <view v-for="r in records" :key="r.id" class="card rec-card" @click="goDetail(r.id)">
      <view class="rec-head">
        <view class="rec-station">{{ r.stationName }}</view>
        <text class="money">￥{{ r.actualChargeFee }}</text>
      </view>
      <view class="rec-sub">{{ r.pileNo }} · {{ r.pileType }} · 实际 {{ actualHours(r) }}h</view>
      <view class="rec-sub">预约时间 {{ r.expectArriveTime }}</view>
    </view>
    <view v-if="records.length === 0" class="empty">还没有已完成的充电记录</view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { orderApi } from '../../api'

const records = ref([])
const totalCost = computed(() => records.value.reduce((n, r) => n + Number(r.actualChargeFee || 0), 0).toFixed(2))
const totalPoints = computed(() => records.value.length * 10)

const actualHours = (row) => {
  if (row.actualArriveTime && row.actualLeaveTime) {
    const ms = new Date(row.actualLeaveTime.replace(/-/g, '/')) - new Date(row.actualArriveTime.replace(/-/g, '/'))
    return Math.max((ms / 3600000).toFixed(1), 0)
  }
  return '-'
}

const goDetail = (id) => uni.navigateTo({ url: `/pages/order/detail?id=${id}` })

const load = async () => {
  try {
    const res = await orderApi.list('2')
    if (res.code === 200) records.value = res.data || []
  } catch (e) { /* 静默 */ }
}
onShow(load)
</script>

<style scoped>
.summary { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16rpx; margin-bottom: 24rpx; }
.sum-card { background: #fff; border-radius: 20rpx; padding: 24rpx 16rpx; text-align: center; }
.sum-label { font-size: 22rpx; color: #6b7280; }
.sum-val { font-size: 32rpx; font-weight: 700; color: #111827; margin-top: 8rpx; }
.sum-val.red { color: #f56c6c; }
.sum-val.green { color: #67c23a; }
.rec-card { padding: 28rpx; }
.rec-head { display: flex; justify-content: space-between; align-items: center; }
.rec-station { font-size: 28rpx; font-weight: 600; color: #111827; }
.money { color: #f56c6c; font-weight: 600; }
.rec-sub { font-size: 24rpx; color: #9ca3af; margin-top: 10rpx; }
</style>
