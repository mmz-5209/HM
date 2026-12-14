<template>
  <view>
    <NavBar title="新建预约" />
    <view class="page-pad">
      <view class="card">
        <view class="card-title">第一步 · 选择充电站</view>
        <view class="tip-line">选择要预约的充电站，下一步选择时段和桩位</view>

        <view class="field">
          <view class="label">搜索站点</view>
          <input class="input" v-model="keyword" placeholder="输入站点名称或地址" placeholder-class="ph"
            confirm-type="search" @confirm="reload" />
        </view>

        <view v-if="loading" class="empty">加载中...</view>
        <view v-else>
          <view v-for="s in list" :key="s.id" class="station-item" @click="choose(s)">
            <view class="station-main">
              <view class="station-name">{{ s.name }}
                <text class="tag" :class="s.type === '快充' ? 'tag-red' : 'tag-green'">{{ s.type }}</text>
              </view>
              <view class="station-meta">空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩 · ￥{{ s.price }}/度 · {{ s.power }}kW</view>
              <view class="station-addr">{{ s.address }}</view>
            </view>
            <text class="arrow">›</text>
          </view>
          <view v-if="list.length === 0" class="empty">暂无符合条件的充电站</view>
        </view>
      </view>
    </view>
    <SupportFab />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { stationApi } from '../../api'

const keyword = ref('')
const list = ref([])
const loading = ref(false)

const reload = async () => {
  loading.value = true
  try {
    const res = await stationApi.list(keyword.value.trim())
    if (res.code === 200) list.value = res.data || []
  } catch (e) { /* 静默 */ } finally { loading.value = false }
}

const choose = (s) => {
  uni.navigateTo({ url: `/pages/reserve/index?stationId=${s.id}` })
}

onShow(reload)
</script>

<style scoped>
.card-title { font-size: 30rpx; font-weight: 600; color: #111827; }
.tip-line { font-size: 24rpx; color: #9ca3af; margin: 8rpx 0 24rpx; }
.field { margin-bottom: 24rpx; }
.input { background: #f5f7fa; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx; }
.ph { color: #9ca3af; }
.station-item { display: flex; align-items: center; gap: 16rpx; padding: 24rpx 0; border-bottom: 1rpx solid #eceef2; }
.station-item:last-child { border-bottom: none; }
.station-main { flex: 1; min-width: 0; }
.station-name { font-size: 28rpx; font-weight: 600; color: #111827; display: flex; align-items: center; gap: 12rpx; }
.station-meta { font-size: 24rpx; color: #6b7280; margin: 10rpx 0; }
.station-addr { font-size: 22rpx; color: #9ca3af; }
.arrow { font-size: 40rpx; color: #c0c4cc; }
.tag { font-size: 20rpx; padding: 2rpx 12rpx; border-radius: 8rpx; }
.tag-red { background: #fef0f0; color: #f56c6c; }
.tag-green { background: #e8f7f2; color: #0ea77b; }
.empty { text-align: center; color: #9ca3af; font-size: 26rpx; padding: 60rpx 0; }
</style>
