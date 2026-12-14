<template>
  <view class="home-page">
    <!-- 欢迎条 -->
    <view class="welcome-bar">
      <view class="welcome-left">
        <view class="welcome-avatar">
          <image v-if="user.avatar" class="welcome-avatar-img" :src="avatarUrl(user.avatar)" mode="aspectFill" />
          <text v-else>{{ nickname.slice(0, 1) }}</text>
        </view>
        <view class="welcome-text">
          <view class="hello">你好，{{ nickname }}</view>
          <view class="sub">今天适合给爱车补一次电，附近有 {{ freeTotal }} 个空闲快充桩</view>
        </view>
      </view>
    </view>

    <!-- 统计卡片 -->
    <view class="stat-grid">
      <view class="stat-card" @click="goRecharge">
        <view class="stat-label">账户余额</view>
        <view class="stat-value">￥{{ Number(user.balance || 0).toFixed(2) }}</view>
        <view class="stat-foot">可用余额</view>
      </view>
      <view class="stat-card" @click="goPoints">
        <view class="stat-label">碳积分</view>
        <view class="stat-value">{{ user.carbonPoints || 0 }}</view>
        <view class="stat-foot">完成充电 +10</view>
      </view>
      <view class="stat-card" @click="goOrders">
        <view class="stat-label">进行中预约</view>
        <view class="stat-value">{{ chargingCount }}</view>
        <view class="stat-foot">待到达 + 充电中</view>
      </view>
      <view class="stat-card" @click="goRecord">
        <view class="stat-label">充电记录</view>
        <view class="stat-value">{{ doneCount }}</view>
        <view class="stat-foot">累计完成</view>
      </view>
    </view>

    <!-- 附近充电站 -->
    <view class="panel">
      <view class="panel-head">
        <view class="panel-title">附近充电站</view>
        <text class="link" @click="goStation">全部站点</text>
      </view>
      <view v-for="s in stations.slice(0, 4)" :key="s.id" class="station-item" @click="goReserve(s.id)">
        <view class="station-main">
          <view class="station-name">{{ s.name }}
            <text class="tag" :class="s.type === '快充' ? 'tag-red' : 'tag-green'">{{ s.type }}</text>
          </view>
          <view class="station-meta">空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩<text v-if="s.reservedPiles" class="reserved-text"> · 已预约 {{ s.reservedPiles }}</text> · ￥{{ s.price }}/度</view>
          <view class="station-addr">{{ s.address }}</view>
        </view>
        <view class="station-op">
          <button class="btn-mini" :disabled="s.freePiles === 0" @click.stop="goReserve(s.id)">预约</button>
        </view>
      </view>
      <view v-if="stations.length === 0" class="empty">暂无站点</view>
    </view>

    <!-- 最近预约 -->
    <view class="panel">
      <view class="panel-head">
        <view class="panel-title">最近预约</view>
        <text class="link" @click="goOrders">全部订单</text>
      </view>
      <view v-for="o in recentOrders" :key="o.id" class="recent-item" @click="goOrderDetail(o.id)">
        <view class="recent-left">
          <view class="recent-name">{{ o.stationName }}</view>
          <view class="recent-sub">{{ o.pileNo }} · {{ o.expectArriveTime }}</view>
        </view>
        <view class="recent-right">
          <text class="status" :class="statusClass(o.status)">{{ o.statusText }}</text>
          <view class="recent-money">￥{{ o.prePayAmount }}</view>
        </view>
      </view>
      <view v-if="recentOrders.length === 0" class="empty">还没有预约记录</view>
    </view>

    <!-- 快捷入口 -->
    <view class="quick-grid">
      <view class="quick-item" @click="goStation">
        <view class="quick-icon">📍</view><text>查充电站</text>
      </view>
      <view class="quick-item" @click="goRecord">
        <view class="quick-icon">🧾</view><text>充电记录</text>
      </view>
      <view class="quick-item" @click="goFault">
        <view class="quick-icon">🔧</view><text>故障报修</text>
      </view>
      <view class="quick-item" @click="goFavorite">
        <view class="quick-icon">⭐</view><text>我的收藏</text>
      </view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { userApi, stationApi, orderApi, favoriteApi } from '../../api'
import { apiUrl } from '../../config'

const avatarUrl = (u) => (u && u.startsWith('http') ? u : apiUrl(u))

const user = ref({})
const stations = ref([])
const orders = ref([])
const favorites = ref([])
const loading = ref(false)

const nickname = computed(() => user.value.nickname || uni.getStorageSync('userName') || '充电用户')
const freeTotal = computed(() => stations.value.reduce((sum, s) => sum + s.freePiles, 0))
const chargingCount = computed(() => orders.value.filter(o => o.status === 0 || o.status === 1).length)
const doneCount = computed(() => orders.value.filter(o => o.status === 2).length)
const recentOrders = computed(() => orders.value.slice(0, 4))

const statusClass = (s) => ['st-warn', 'st-success', 'st-info', 'st-danger'][s] || 'st-info'

const goStation = () => uni.switchTab({ url: '/pages/station/list' })
const goRecharge = () => uni.navigateTo({ url: '/pages/recharge/index' })
const goPoints = () => uni.navigateTo({ url: '/pages/points/index' })
const goOrders = () => uni.switchTab({ url: '/pages/order/list' })
const goRecord = () => uni.navigateTo({ url: '/pages/record/index' })
const goFault = () => uni.navigateTo({ url: '/pages/fault/index' })
const goFavorite = () => uni.navigateTo({ url: '/pages/favorite/index' })
const goReserve = (id) => uni.navigateTo({ url: `/pages/reserve/index?stationId=${id}` })
const goOrderDetail = (id) => uni.navigateTo({ url: `/pages/order/detail?id=${id}` })

const loadAll = async () => {
  loading.value = true
  const logged = !!uni.getStorageSync('userPhone')
  // 并发请求，不再逐个等待，缩短首屏加载时间
  const tasks = [
    stationApi.list('').then(r => { if (r.code === 200) stations.value = r.data }).catch(() => {}),
  ]
  if (logged) {
    tasks.push(
      userApi.info().then(r => { if (r.code === 200) user.value = r.data }).catch(() => {}),
      orderApi.list('all').then(r => { if (r.code === 200) orders.value = r.data }).catch(() => {}),
      favoriteApi.list().then(r => { if (r.code === 200) favorites.value = r.data }).catch(() => {}),
    )
  }
  await Promise.all(tasks)
  loading.value = false
}

onShow(loadAll)
onShow(() => { loadAll() })
</script>

<style scoped>
.home-page { padding: 24rpx; }
.welcome-bar {
  background: linear-gradient(135deg, #0b3d33 0%, #0d9469 58%, #0891b2 100%);
  border-radius: 24rpx; padding: 32rpx; color: #fff; margin-bottom: 24rpx;
}
.welcome-left { display: flex; align-items: center; gap: 20rpx; }
.welcome-avatar {
  width: 80rpx; height: 80rpx; border-radius: 50%; background: rgba(255,255,255,0.25);
  display: flex; align-items: center; justify-content: center; font-size: 32rpx; font-weight: 700;
  overflow: hidden; flex-shrink: 0;
}
.welcome-avatar-img { width: 100%; height: 100%; border-radius: 50%; display: block; }
.hello { font-size: 32rpx; font-weight: 700; }
.sub { margin-top: 8rpx; font-size: 24rpx; opacity: 0.88; }

.stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20rpx; margin-bottom: 24rpx; }
.stat-card { background: #fff; border-radius: 20rpx; padding: 28rpx; }
.stat-label { font-size: 26rpx; color: #6b7280; }
.stat-value { font-size: 40rpx; font-weight: 700; color: #111827; margin: 12rpx 0; }
.stat-foot { font-size: 22rpx; color: #9ca3af; }

.panel { background: #fff; border-radius: 20rpx; padding: 28rpx; margin-bottom: 24rpx; }
.panel-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20rpx; }
.panel-title { font-size: 30rpx; font-weight: 600; color: #111827; }
.link { color: #0ea77b; font-size: 26rpx; }

.station-item { display: flex; justify-content: space-between; align-items: center; padding: 20rpx 0; border-bottom: 1rpx solid #eceef2; }
.station-item:last-child { border-bottom: none; }
.station-main { flex: 1; min-width: 0; }
.station-name { font-size: 28rpx; font-weight: 600; color: #111827; display: flex; gap: 12rpx; align-items: center; }
.tag { font-size: 20rpx; padding: 2rpx 12rpx; border-radius: 8rpx; }
.tag-red { background: #fef0f0; color: #f56c6c; }
.tag-green { background: #e8f7f2; color: #0ea77b; }
.station-meta { font-size: 24rpx; color: #6b7280; margin: 10rpx 0; }
.reserved-text { color: #409eff; }
.station-addr { font-size: 22rpx; color: #9ca3af; }
.btn-mini { background: #0ea77b; color: #fff; font-size: 24rpx; border-radius: 12rpx; padding: 0 24rpx; height: 56rpx; line-height: 56rpx; margin: 0; }
.btn-mini[disabled] { background: #f2f3f5; color: #9ca3af; }

.recent-item { display: flex; justify-content: space-between; align-items: center; padding: 20rpx 0; }
.recent-left { flex: 1; }
.recent-name { font-size: 28rpx; font-weight: 600; color: #111827; }
.recent-sub { font-size: 22rpx; color: #9ca3af; margin-top: 6rpx; }
.recent-right { text-align: right; }
.recent-money { font-size: 26rpx; color: #f56c6c; font-weight: 600; margin-top: 6rpx; }
.status { font-size: 22rpx; padding: 4rpx 14rpx; border-radius: 8rpx; }
.st-warn { background: #fdf6ec; color: #e6a23c; }
.st-success { background: #e8f7f2; color: #0ea77b; }
.st-info { background: #f2f3f5; color: #6b7280; }
.st-danger { background: #fef0f0; color: #f56c6c; }

.quick-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20rpx; }
.quick-item { display: flex; flex-direction: column; align-items: center; gap: 12rpx; padding: 24rpx 0; background: #fff; border-radius: 20rpx; font-size: 24rpx; color: #6b7280; }
.quick-icon { font-size: 36rpx; }
.empty { text-align: center; color: #9ca3af; font-size: 26rpx; padding: 40rpx 0; }
</style>
