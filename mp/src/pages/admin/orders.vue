<template>
  <view>
    <NavBar title="订单管理" />
    <view class="page-pad">
    <scroll-view scroll-x class="tabs">
      <view v-for="t in tabs" :key="t.key" class="tab" :class="{ active: status === t.key }" @click="status = t.key; load()">
        {{ t.label }}
      </view>
    </scroll-view>

    <view v-for="o in list" :key="o.id" class="card order-card">
      <view class="order-head">
        <view class="order-no">{{ o.orderNo }}</view>
        <text class="tag" :class="statusTag(o.status)">{{ o.statusText }}</text>
      </view>
      <view class="order-body">
        <view class="order-station">{{ o.stationName }} · {{ o.pileNo }}</view>
        <view class="order-sub">用户 {{ o.userPhone }} · {{ o.pileType }} · {{ o.durationHours }} 小时</view>
        <view class="order-sub">到达 {{ o.expectArriveTime }}</view>
      </view>
      <view class="order-foot">
        <text class="money">预付 ￥{{ o.prePayAmount }} · 实付 ￥{{ o.actualChargeFee }}</text>
        <view class="ops">
          <button v-if="o.status === 0" class="btn-primary btn-sm" @click="openVerify(o)">核销</button>
          <button v-if="o.status === 0 || o.status === 1" class="btn-danger btn-sm" @click="cancel(o)">取消</button>
        </view>
      </view>
    </view>
    <view v-if="list.length === 0" class="empty">暂无订单</view>

    <!-- 核销弹层 -->
    <view v-if="verifyShow" class="overlay" @click="verifyShow = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">人工核销</view>
        <view class="field">
          <view class="label">充电密码（可留空）</view>
          <input class="input" v-model="verifyPwd" type="number" maxlength="6" placeholder="6 位密码" placeholder-class="ph" />
        </view>
        <view class="dialog-ops">
          <button class="btn-plain" @click="verifyShow = false">取消</button>
          <button class="btn-primary" :loading="acting" @click="confirmVerify">确认核销</button>
        </view>
      </view>
    </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'

const tabs = [
  { key: 'all', label: '全部' }, { key: '0', label: '待核销' }, { key: '1', label: '充电中' },
  { key: '2', label: '已完成' }, { key: '3', label: '已取消' },
]
const status = ref('all')
const list = ref([])
const verifyShow = ref(false)
const verifyTarget = ref(null)
const verifyPwd = ref('')
const acting = ref(false)

const statusTag = (s) => ['tag-warn', 'tag-green', 'tag-info', 'tag-red'][s] || 'tag-info'

const load = async () => {
  try {
    const res = await adminApi.orders({ status: status.value === 'all' ? '' : status.value, size: 50 })
    if (res.code === 200) list.value = (res.data.list) || res.data || []
  } catch (e) { /* 静默 */ }
}

const openVerify = (o) => { verifyTarget.value = o; verifyPwd.value = ''; verifyShow.value = true }
const confirmVerify = async () => {
  acting.value = true
  try {
    const res = await adminApi.verifyOrder({ orderId: verifyTarget.value.id, password: verifyPwd.value || undefined })
    if (res.code === 200) { uni.showToast({ title: '核销成功', icon: 'success' }); verifyShow.value = false; load() }
  } finally { acting.value = false }
}

const cancel = (o) => {
  uni.showModal({
    title: '取消订单', content: `确认后台取消订单 ${o.orderNo}？费用将退回余额。`, confirmText: '取消订单', confirmColor: '#f56c6c',
    success: async (r) => {
      if (!r.confirm) return
      const res = await adminApi.cancelOrder(o.id)
      if (res.code === 200) { uni.showToast({ title: '已取消', icon: 'success' }); load() }
    },
  })
}

onMounted(load)
</script>

<style scoped>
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
.money { font-size: 24rpx; color: #6b7280; }
.ops { display: flex; gap: 12rpx; }
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 82%; background: #fff; border-radius: 24rpx; padding: 32rpx; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 24rpx; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
