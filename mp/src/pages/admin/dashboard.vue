<template>
  <view>
    <NavBar title="管理看板" />
    <view class="page-pad">
    <!-- 顶部 -->
    <view class="dash-head">
      <view>
        <view class="hello">管理看板</view>
        <view class="sub">欢迎回来，{{ adminName }}</view>
      </view>
      <view class="head-ops">
        <button class="btn-plain btn-sm" @click="goApiConfig">接口地址</button>
        <button class="btn-plain btn-sm" @click="logout">退出</button>
      </view>
    </view>

    <!-- 统计卡 -->
    <view class="stat-grid">
      <view class="stat-card">
        <view class="stat-label">注册用户</view>
        <view class="stat-value">{{ d.userCount || 0 }}</view>
      </view>
      <view class="stat-card">
        <view class="stat-label">在线桩位</view>
        <view class="stat-value">{{ d.onlinePile || 0 }}/{{ d.totalPile || 0 }}</view>
        <view class="stat-foot">在线率 {{ d.onlineRate || 0 }}%</view>
      </view>
      <view class="stat-card">
        <view class="stat-label">今日订单</view>
        <view class="stat-value">{{ d.todayOrder || 0 }}</view>
      </view>
      <view class="stat-card">
        <view class="stat-label">今日收入</view>
        <view class="stat-value">￥{{ Number(d.todayIncome || 0).toFixed(2) }}</view>
      </view>
    </view>

    <!-- 功能入口 -->
    <view class="card">
      <view class="quick-grid">
        <view class="quick-item" @click="go('/pages/admin/users')"><text class="qi">👥</text><text>用户</text></view>
        <view class="quick-item" @click="go('/pages/admin/stations')"><text class="qi">📍</text><text>站点</text></view>
        <view class="quick-item" @click="go('/pages/admin/piles')"><text class="qi">🔌</text><text>桩位</text></view>
        <view class="quick-item" @click="go('/pages/admin/orders')"><text class="qi">📋</text><text>订单</text></view>
        <view class="quick-item" @click="go('/pages/admin/faults')"><text class="qi">🔧</text><text>工单</text></view>
        <view class="quick-item" @click="go('/pages/admin/support')"><text class="qi">💬</text><text>客服</text></view>
        <view class="quick-item" @click="go('/pages/admin/finance')"><text class="qi">💰</text><text>财务</text></view>
        <view class="quick-item" @click="go('/pages/admin/rule')"><text class="qi">⚙️</text><text>规则</text></view>
        <view class="quick-item" @click="go('/pages/admin/setting')"><text class="qi">🖥️</text><text>设置</text></view>
      </view>
    </view>

    <!-- 近7日趋势 -->
    <view class="card">
      <view class="card-title">近 7 日趋势</view>
      <view v-for="t in trend" :key="t.date" class="trend-row">
        <text class="trend-date">{{ t.date }}</text>
        <view class="trend-bar">
          <view class="bar-fill" :style="{ width: trendWidth(t.orders) }"></view>
        </view>
        <text class="trend-num">{{ t.orders }} 单 · ￥{{ Number(t.income).toFixed(1) }}</text>
      </view>
      <view v-if="trend.length === 0" class="empty">暂无趋势数据</view>
    </view>

    <!-- 最新订单 -->
    <view class="card">
      <view class="card-title">最新订单</view>
      <view v-for="o in recentOrders" :key="o.id" class="mini-row" @click="go('/pages/admin/orders')">
        <view class="mini-main">
          <view class="mini-name">{{ o.stationName }} · {{ o.pileNo }}</view>
          <view class="mini-sub">{{ o.orderNo }} · {{ o.userPhone }}</view>
        </view>
        <text class="tag" :class="statusTag(o.status)">{{ o.statusText }}</text>
      </view>
      <view v-if="recentOrders.length === 0" class="empty">暂无订单</view>
    </view>

    <!-- 待处理工单 -->
    <view class="card">
      <view class="card-title">待处理工单</view>
      <view v-for="t in pendingFaults" :key="t.id" class="mini-row" @click="go('/pages/admin/faults')">
        <view class="mini-main">
          <view class="mini-name">{{ t.stationName }} · {{ t.pileNo }}</view>
          <view class="mini-sub">{{ t.type }} · {{ t.reportUser }}</view>
        </view>
        <text class="tag" :class="t.status === 'done' ? 'tag-green' : 'tag-warn'">{{ t.statusText }}</text>
      </view>
      <view v-if="pendingFaults.length === 0" class="empty">暂无待处理工单</view>
    </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { adminApi } from '../../api'

const d = ref({})
const trend = ref([])
const recentOrders = ref([])
const pendingFaults = ref([])
const adminName = ref(uni.getStorageSync('adminName') || '管理员')

const statusTag = (s) => ['tag-warn', 'tag-green', 'tag-info', 'tag-red'][s] || 'tag-info'
const maxOrders = computed(() => Math.max(...trend.value.map(t => t.orders), 1))
const trendWidth = (n) => `${Math.round((n / maxOrders.value) * 100)}%`

const load = async () => {
  try {
    const res = await adminApi.dashboard()
    if (res.code === 200) {
      d.value = res.data
      trend.value = res.data.trend || []
      recentOrders.value = res.data.recentOrders || []
      pendingFaults.value = res.data.pendingFaults || []
    }
  } catch (e) { /* 静默 */ }
}

const go = (url) => uni.navigateTo({ url })
const goApiConfig = () => uni.navigateTo({ url: '/pages/settings/api' })
const logout = () => {
  uni.showModal({
    title: '退出后台', content: '确认退出管理员登录？', confirmText: '退出', confirmColor: '#f56c6c',
    success: (r) => {
      if (!r.confirm) return
      uni.removeStorageSync('adminToken')
      uni.removeStorageSync('adminName')
      uni.reLaunch({ url: '/pages/admin/login' })
    },
  })
}

onShow(() => {
  if (!uni.getStorageSync('adminToken')) return uni.reLaunch({ url: '/pages/admin/login' })
  load()
})
</script>

<style scoped>
.dash-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24rpx; }
.head-ops { display: flex; gap: 12rpx; }
.hello { font-size: 36rpx; font-weight: 700; color: #111827; }
.sub { font-size: 24rpx; color: #6b7280; margin-top: 8rpx; }
.stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16rpx; margin-bottom: 24rpx; }
.stat-card { background: #fff; border-radius: 20rpx; padding: 28rpx; }
.stat-label { font-size: 24rpx; color: #6b7280; }
.stat-value { font-size: 38rpx; font-weight: 700; margin: 12rpx 0 6rpx; }
.stat-foot { font-size: 22rpx; color: #9ca3af; }
.quick-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20rpx; }
.quick-item { display: flex; flex-direction: column; align-items: center; gap: 10rpx; padding: 24rpx 0; font-size: 24rpx; color: #6b7280; }
.qi { font-size: 36rpx; }
.trend-row { display: flex; align-items: center; gap: 16rpx; padding: 14rpx 0; }
.trend-date { width: 90rpx; font-size: 22rpx; color: #6b7280; }
.trend-bar { flex: 1; height: 16rpx; background: #f2f3f5; border-radius: 999rpx; overflow: hidden; }
.bar-fill { height: 100%; background: #0ea77b; border-radius: 999rpx; }
.trend-num { width: 200rpx; text-align: right; font-size: 22rpx; color: #6b7280; }
.mini-row { display: flex; justify-content: space-between; align-items: center; padding: 20rpx 0; border-bottom: 1rpx solid #eceef2; }
.mini-row:last-child { border-bottom: none; }
.mini-main { flex: 1; }
.mini-name { font-size: 26rpx; font-weight: 600; color: #111827; }
.mini-sub { font-size: 22rpx; color: #9ca3af; margin-top: 6rpx; }
</style>
