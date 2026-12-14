<template>
  <view class="map-page">
    <view class="map-wrap">
      <map class="map" :latitude="center.lat" :longitude="center.lng" :markers="markers" :scale="13"
        @markertap="onMarkerTap" />
      <view class="search-bar">
        <input class="search-input" v-model="keyword" placeholder="搜索附近充电站" placeholder-class="ph"
          confirm-type="search" @confirm="reload" />
        <button class="locate-btn" @click="locate">定位</button>
      </view>
    </view>

    <!-- 底部站点卡片 -->
    <scroll-view scroll-y class="station-panel">
      <view v-for="s in list" :key="s.id" class="card station-card"
        :class="{ active: selectedId === s.id }" @click="pick(s.id)">
        <view class="station-head">
          <view class="station-name">{{ s.name }}</view>
          <text class="tag" :class="s.type === '快充' ? 'tag-red' : 'tag-green'">{{ s.type }}</text>
        </view>
        <view class="station-meta">空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩<text v-if="s.reservedPiles" class="reserved-text"> · 已预约 {{ s.reservedPiles }}</text> · ￥{{ s.price }}/度</view>
        <view class="station-addr">{{ s.address }}</view>
        <view class="station-ops">
          <button class="btn-plain btn-sm" @click="goReserve(s.id)">查看桩位</button>
          <button class="btn-primary btn-sm" :disabled="s.freePiles === 0" @click="goReserve(s.id)">预约</button>
        </view>
      </view>
      <view v-if="list.length === 0" class="empty">地图周边暂无站点</view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { stationApi } from '../../api'

const keyword = ref('')
const list = ref([])
const selectedId = ref(null)
// 默认重庆主城坐标
const center = ref({ lat: 29.563, lng: 106.551 })

const markers = computed(() => list.value.map((s, i) => ({
  id: i,
  stationId: s.id,
  latitude: Number(s.lat),
  longitude: Number(s.lng),
  title: s.name,
  callout: {
    content: `${s.name}\n空闲 ${s.freePiles}/${s.totalPiles} · ￥${s.price}/度`,
    display: 'BYCLICK',
    borderRadius: 8,
    padding: 8,
    bgColor: '#ffffff',
    color: '#111827',
  },
})))

const reload = async () => {
  try {
    const res = await stationApi.list(keyword.value.trim())
    if (res.code === 200) {
      list.value = res.data || []
      const first = list.value[0]
      if (first) center.value = { lat: Number(first.lat), lng: Number(first.lng) }
    }
  } catch (e) { /* 静默 */ }
}

const onMarkerTap = (e) => {
  const m = markers.value.find(x => x.id === e.markerId)
  if (m) pick(m.stationId)
}
const pick = (id) => {
  selectedId.value = id
  const s = list.value.find(x => x.id === id)
  if (s) center.value = { lat: Number(s.lat), lng: Number(s.lng) }
}
const goReserve = (id) => uni.navigateTo({ url: `/pages/reserve/index?stationId=${id}` })

const locate = () => {
  uni.getLocation({
    type: 'gcj02',
    success: (p) => {
      center.value = { lat: p.latitude, lng: p.longitude }
      uni.setStorageSync('userLocation', { lat: p.latitude, lng: p.longitude })
      uni.showToast({ title: '已定位到当前位置', icon: 'none' })
    },
    fail: () => uni.showToast({ title: '定位失败，请检查定位权限', icon: 'none' }),
  })
}

onShow(() => {
  const saved = uni.getStorageSync('userLocation')
  if (saved && saved.lat && saved.lng) center.value = { lat: saved.lat, lng: saved.lng }
  reload()
})
onShow(() => { reload() })
</script>

<style scoped>
.map-page { height: 100vh; display: flex; flex-direction: column; }
.map-wrap { position: relative; height: 52vh; }
.map { width: 100%; height: 100%; }
.search-bar { position: absolute; top: 24rpx; left: 24rpx; right: 24rpx; }
.search-input { background: #fff; border-radius: 14rpx; padding: 20rpx 24rpx; font-size: 28rpx; }
.locate-btn { background: #0ea77b; color: #fff; font-size: 24rpx; border-radius: 14rpx; margin: 0; padding: 0 20rpx; height: 64rpx; line-height: 64rpx; white-space: nowrap; }
.station-panel { flex: 1; padding: 24rpx; box-sizing: border-box; }
.station-card { padding: 28rpx; }
.station-card.active { border: 2rpx solid #0ea77b; }
.station-head { display: flex; justify-content: space-between; align-items: center; }
.station-name { font-size: 28rpx; font-weight: 600; color: #111827; }
.station-meta { font-size: 24rpx; color: #6b7280; margin: 12rpx 0; }
.reserved-text { color: #409eff; }
.station-addr { font-size: 22rpx; color: #9ca3af; margin-bottom: 16rpx; }
.station-ops { display: flex; justify-content: flex-end; gap: 16rpx; }
</style>
