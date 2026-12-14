<template>
  <view>
    <NavBar title="财务概览" />
    <view class="page-pad">
    <view class="stat-grid">
      <view class="stat-card"><view class="stat-label">累计充电收入</view><view class="stat-value">￥{{ Number(d.totalIncome || 0).toFixed(2) }}</view></view>
      <view class="stat-card"><view class="stat-label">本月收入</view><view class="stat-value">￥{{ Number(d.monthIncome || 0).toFixed(2) }}</view></view>
      <view class="stat-card"><view class="stat-label">累计充值</view><view class="stat-value">￥{{ Number(d.totalRecharge || 0).toFixed(2) }}</view></view>
      <view class="stat-card"><view class="stat-label">今日充值</view><view class="stat-value">{{ d.todayRechargeCount || 0 }} 笔</view><view class="stat-foot">￥{{ Number(d.todayRechargeAmount || 0).toFixed(2) }}</view></view>
    </view>

    <!-- 订单流水 -->
    <view class="card">
      <view class="card-title">充电订单流水</view>
      <view v-for="o in orderFlow" :key="o.id" class="flow-row">
        <view class="flow-main">
          <view class="flow-name">{{ o.stationName }} · {{ o.pileNo }}</view>
          <view class="flow-sub">{{ o.orderNo }} · {{ o.userPhone }}</view>
        </view>
        <view class="flow-right">
          <text class="money">￥{{ o.actualChargeFee }}</text>
          <text class="tag" :class="o.payStatus === '已支付' ? 'tag-green' : 'tag-red'">{{ o.payStatus }}</text>
        </view>
      </view>
      <view v-if="orderFlow.length === 0" class="empty">暂无订单流水</view>
    </view>

    <!-- 充值流水 -->
    <view class="card">
      <view class="card-title">用户充值流水</view>
      <view v-for="r in rechargeFlow" :key="r.id" class="flow-row">
        <view class="flow-main">
          <view class="flow-name">{{ r.flowNo }}</view>
          <view class="flow-sub">{{ r.userPhone }} · {{ r.payType }} · {{ r.time }}</view>
        </view>
        <view class="flow-right">
          <text class="money green">+￥{{ r.amount }}</text>
          <text class="tag" :class="r.status === 'ok' ? 'tag-green' : 'tag-red'">{{ r.status === 'ok' ? '成功' : '失败' }}</text>
        </view>
      </view>
      <view v-if="rechargeFlow.length === 0" class="empty">暂无充值流水</view>
    </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'

const d = ref({})
const orderFlow = ref([])
const rechargeFlow = ref([])

const load = async () => {
  try {
    const res = await adminApi.finance()
    if (res.code === 200) {
      d.value = res.data
      orderFlow.value = res.data.orderFlow || []
      rechargeFlow.value = res.data.rechargeFlow || []
    }
  } catch (e) { /* 静默 */ }
}
onMounted(load)
</script>

<style scoped>
.stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16rpx; margin-bottom: 24rpx; }
.stat-card { background: #fff; border-radius: 20rpx; padding: 28rpx; }
.stat-label { font-size: 24rpx; color: #6b7280; }
.stat-value { font-size: 34rpx; font-weight: 700; margin: 12rpx 0 6rpx; }
.stat-foot { font-size: 22rpx; color: #9ca3af; }
.flow-row { display: flex; justify-content: space-between; align-items: center; padding: 20rpx 0; border-bottom: 1rpx solid #eceef2; }
.flow-row:last-child { border-bottom: none; }
.flow-main { flex: 1; }
.flow-name { font-size: 26rpx; font-weight: 600; color: #111827; }
.flow-sub { font-size: 22rpx; color: #9ca3af; margin-top: 6rpx; }
.flow-right { display: flex; flex-direction: column; align-items: flex-end; gap: 8rpx; }
.money { font-weight: 600; color: #f56c6c; }
.money.green { color: #67c23a; }
</style>
