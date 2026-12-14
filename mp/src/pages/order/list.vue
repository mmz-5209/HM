<template>
  <view>
    <NavBar title="我的预约" :showBack="false" />
    <view class="page-pad">
    <!-- 顶部工具 -->
    <view class="tools">
      <button class="btn-primary btn-sm" @click="goNewReserve">新建预约</button>
    </view>

    <!-- 状态筛选 -->
    <scroll-view scroll-x class="tabs">
      <view v-for="t in tabs" :key="t.key" class="tab" :class="{ active: activeTab === t.key }"
        @click="activeTab = t.key">{{ t.label }}</view>
    </scroll-view>

    <!-- 订单卡片 -->
    <view v-for="o in filtered" :key="o.id" class="card order-card" @click="goDetail(o.id)">
      <view class="order-head">
        <view class="order-no">{{ o.orderNo }}</view>
        <text class="tag" :class="statusTag(o.status)">{{ o.statusText }}</text>
      </view>
      <view class="order-body">
        <view class="order-station">{{ o.stationName }}</view>
        <view class="order-sub">{{ o.pileNo }} · {{ o.pileType }} · {{ o.durationHours }} 小时</view>
        <view class="order-sub">到达 {{ o.expectArriveTime }}</view>
      </view>
      <view class="order-foot">
        <text class="money">预付 ￥{{ o.prePayAmount }}</text>
        <view class="ops">
          <button class="btn-plain btn-sm" @click="goDetail(o.id)">详情</button>
          <button v-if="o.status === 0" class="btn-primary btn-sm" @click="goDetail(o.id)">核销</button>
          <button v-if="o.status === 0" class="btn-danger btn-sm" @click="cancelOrder(o)">取消</button>
          <button v-if="o.status === 1" class="btn-plain btn-sm" @click="stopOrder(o)">结束充电</button>
        </view>
      </view>
    </view>
    <view v-if="filtered.length === 0" class="empty">暂无订单记录</view>

    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { orderApi } from '../../api'

const tabs = [
  { key: 'all', label: '全部' },
  { key: '0', label: '待核销' },
  { key: '1', label: '充电中' },
  { key: '2', label: '已完成' },
  { key: '3', label: '已取消' },
]
const activeTab = ref('all')
const orders = ref([])

const filtered = computed(() => activeTab.value === 'all' ? orders.value : orders.value.filter(o => String(o.status) === activeTab.value))
const statusTag = (s) => ['tag-warn', 'tag-green', 'tag-info', 'tag-red'][s] || 'tag-info'

const loadOrders = async () => {
  try {
    const res = await orderApi.list('all')
    if (res.code === 200) orders.value = res.data || []
  } catch (e) { /* 静默 */ }
}

const goDetail = (id) => uni.navigateTo({ url: `/pages/order/detail?id=${id}` })
const goNewReserve = () => uni.navigateTo({ url: '/pages/reserve/new' })

const cancelOrder = (row) => {
  uni.showModal({
    title: '取消预约', content: `取消后预付款原路退回余额，确认取消订单 ${row.orderNo}？`,
    confirmText: '确认取消', confirmColor: '#f56c6c',
    success: async (r) => {
      if (!r.confirm) return
      const res = await orderApi.cancel(row.id)
      if (res.code === 200) { uni.showToast({ title: `已取消，退款 ￥${res.data.refundAmount}`, icon: 'none' }); loadOrders() }
    },
  })
}
const stopOrder = (row) => {
  uni.showModal({
    title: '结束充电', content: '将按实际充电时长结算，多付部分自动退回余额。',
    confirmText: '结束并结算',
    success: async (r) => {
      if (!r.confirm) return
      const res = await orderApi.stop(row.id)
      if (res.code === 200) { uni.showToast({ title: `实付 ￥${res.data.actualChargeFee}，退款 ￥${res.data.refundAmount}`, icon: 'none' }); loadOrders() }
    },
  })
}

onShow(loadOrders)
</script>

<style scoped>
.tools { display: flex; justify-content: flex-end; gap: 16rpx; margin-bottom: 24rpx; }
.tabs { white-space: nowrap; margin-bottom: 24rpx; }
.tab { display: inline-block; padding: 12rpx 28rpx; margin-right: 16rpx; background: #fff; border-radius: 999rpx; font-size: 26rpx; color: #6b7280; }
.tab.active { background: #0ea77b; color: #fff; }
.order-card { padding: 28rpx; }
.order-head { display: flex; justify-content: space-between; align-items: center; }
.order-no { font-size: 24rpx; color: #6b7280; }
.order-body { margin: 18rpx 0; }
.order-station { font-size: 28rpx; font-weight: 600; color: #111827; }
.order-sub { font-size: 24rpx; color: #9ca3af; margin-top: 8rpx; }
.order-foot { display: flex; justify-content: space-between; align-items: center; }
.money { font-size: 26rpx; color: #f56c6c; font-weight: 600; }
.ops { display: flex; gap: 12rpx; }
</style>
