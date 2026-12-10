<template>
  <view class="page-pad">
    <!-- 顶部工具 -->
    <view class="tools">
      <button class="btn-plain btn-sm" @click="openRecommend">🤖 AI 推荐</button>
      <button class="btn-primary btn-sm" @click="goStation">新建预约</button>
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

    <!-- AI 推荐弹层 -->
    <view v-if="aiShow" class="overlay" @click="aiShow = false">
      <view class="ai-panel" @click.stop>
        <view class="ai-title">🤖 AI 智能推荐充电桩</view>
        <view class="ai-filter">
          <text class="filter-label">预计时长</text>
          <view class="chip-row">
            <view v-for="h in [1, 2, 3, 4, 5, 6]" :key="h" class="chip" :class="{ active: hours === h }"
              @click="hours = h">{{ h }}h</view>
          </view>
          <button class="btn-primary btn-sm" :loading="aiLoading" @click="runRecommend">智能排序</button>
        </view>
        <scroll-view scroll-y class="ai-list">
          <view v-for="(r, i) in recommendList" :key="r.id" class="rec-item">
            <view class="rec-rank" :class="rankClass(i)">{{ i + 1 }}</view>
            <view class="rec-main">
              <view class="rec-name">{{ r.name }}</view>
              <view class="rec-meta">距离 {{ r.dist }}km · ￥{{ r.price }}/度 · {{ r.power }}kW</view>
              <view class="rec-reason">{{ r.reason }}</view>
            </view>
            <view class="rec-side">
              <view class="rec-score">{{ r.total }}</view>
              <button class="btn-primary btn-sm" :disabled="r.freePiles === 0" @click="choose(r)">选择</button>
            </view>
          </view>
          <view v-if="recommendList.length === 0" class="empty">暂无可推荐站点</view>
        </scroll-view>
        <view class="ai-note">* 基于距离、价格、功率、空闲桩位加权综合评分</view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { orderApi, stationApi } from '../../api'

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
const goStation = () => uni.switchTab({ url: '/pages/station/list' })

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

// ===== AI 推荐 =====
const aiShow = ref(false)
const aiLoading = ref(false)
const stations = ref([])
const recommendList = ref([])
const hours = ref(2)
const curPos = ref({ lng: 106.5516, lat: 29.5630 })

const clamp = (v, min = 0, max = 100) => Math.min(max, Math.max(min, v))
function haversine(lng1, lat1, lng2, lat2) {
  if (lng1 == null || lat1 == null || lng2 == null || lat2 == null) return 999
  const R = 6371, toR = d => d * Math.PI / 180
  const dLat = toR(lat2 - lat1), dLng = toR(lng2 - lng1)
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toR(lat1)) * Math.cos(toR(lat2)) * Math.sin(dLng / 2) ** 2
  return 2 * R * Math.asin(Math.sqrt(a))
}
function distScoreOf(d) {
  if (d <= 3) return 100
  if (d <= 10) return 100 - (d - 3) / 7 * 40
  return clamp(100 - (d - 10) / 20 * 80, 20, 100)
}
function buildReason(s, priceScore) {
  const parts = []
  if (priceScore >= 80) parts.push(`价格优惠￥${s.price}/度`)
  parts.push(`${s.type}${s.power}kW`)
  if ((s.freeRate || 0) >= 80) parts.push('空闲充足')
  return parts.slice(0, 2).join(' · ')
}
async function loadStations() {
  if (stations.value.length) return
  const res = await stationApi.list('')
  if (res.code === 200) stations.value = res.data || []
}
function computeRecommend() {
  const list = stations.value.map(s => {
    const dist = haversine(curPos.value.lng, curPos.value.lat, s.lng, s.lat)
    const distScore = Math.round(distScoreOf(dist))
    const priceScore = Math.round(clamp((1.5 - (s.price || 1.2)) / 0.5 * 100))
    const powerScore = Math.round(clamp(((s.power || 0) - 7) / (120 - 7) * 100))
    const freeScore = s.freeRate || 0
    const total = (distScore * 0.35 + priceScore * 0.25 + powerScore * 0.25 + freeScore * 0.15).toFixed(1)
    return { ...s, dist: dist.toFixed(1), distScore, priceScore, powerScore, total, reason: buildReason(s, priceScore) }
  })
  list.sort((a, b) => b.total - a.total)
  recommendList.value = list
}
async function runRecommend() {
  aiLoading.value = true
  try {
    await loadStations()
    await new Promise(r => setTimeout(r, 400))
    computeRecommend()
  } finally { aiLoading.value = false }
}
function openRecommend() {
  aiShow.value = true
  uni.getLocation({ type: 'gcj02', success: p => { curPos.value = { lng: p.longitude, lat: p.latitude } } })
  runRecommend()
}
function rankClass(i) { return ['rank-1', 'rank-2', 'rank-3'][i] || 'rank-n' }
function choose(row) {
  aiShow.value = false
  uni.navigateTo({ url: `/pages/reserve/index?stationId=${row.id}&hours=${hours.value}` })
}

onMounted(loadOrders)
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

.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: flex-end; }
.ai-panel { width: 100%; height: 78vh; background: #fff; border-radius: 28rpx 28rpx 0 0; padding: 32rpx; display: flex; flex-direction: column; }
.ai-title { font-size: 30rpx; font-weight: 700; margin-bottom: 24rpx; }
.ai-filter { display: flex; align-items: center; gap: 16rpx; background: #f7f9fc; border-radius: 16rpx; padding: 20rpx; margin-bottom: 20rpx; flex-wrap: wrap; }
.filter-label { font-size: 24rpx; color: #6b7280; }
.chip-row { display: flex; flex-wrap: wrap; gap: 12rpx; flex: 1; }
.chip { padding: 8rpx 20rpx; background: #fff; border-radius: 10rpx; font-size: 22rpx; color: #6b7280; }
.chip.active { background: #0ea77b; color: #fff; }
.ai-list { flex: 1; }
.rec-item { display: flex; gap: 20rpx; padding: 24rpx 0; border-bottom: 1rpx solid #eceef2; }
.rec-rank { width: 48rpx; height: 48rpx; border-radius: 12rpx; display: flex; align-items: center; justify-content: center; font-size: 24rpx; font-weight: 700; }
.rank-1 { background: #fde2e2; color: #f56c6c; }
.rank-2 { background: #eef1f6; color: #606266; }
.rank-3 { background: #e8f7f2; color: #0ea77b; }
.rank-n { background: #f2f3f5; color: #909399; }
.rec-main { flex: 1; }
.rec-name { font-size: 28rpx; font-weight: 600; color: #111827; }
.rec-meta { font-size: 22rpx; color: #9ca3af; margin: 6rpx 0; }
.rec-reason { font-size: 22rpx; color: #529b2e; }
.rec-side { text-align: right; }
.rec-score { font-size: 30rpx; font-weight: 700; color: #67c23a; margin-bottom: 12rpx; }
.ai-note { font-size: 22rpx; color: #9ca3af; margin-top: 16rpx; }
</style>
