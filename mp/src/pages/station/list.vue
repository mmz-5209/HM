<template>
  <view class="page-pad">
    <!-- 搜索 -->
    <view class="search-bar">
      <input class="search-input" v-model="keyword" placeholder="搜索充电站名称 / 地址" placeholder-class="ph"
        confirm-type="search" @confirm="reload" />
      <button class="btn-plain btn-sm" @click="reload">搜索</button>
    </view>

    <!-- 排序 -->
    <scroll-view scroll-x class="sort-bar">
      <view v-for="s in sorts" :key="s.key" class="sort-item" :class="{ active: sort === s.key }"
        @click="sort = s.key">
        {{ s.label }}
      </view>
    </scroll-view>

    <!-- 站点列表 -->
    <view v-for="s in filtered" :key="s.id" class="card station-card">
      <view class="station-head" @click="goReserve(s.id)">
        <view class="station-name">{{ s.name }}
          <text class="tag" :class="s.type === '快充' ? 'tag-red' : 'tag-green'">{{ s.type }}</text>
        </view>
        <view class="fav" @click.stop="toggleFav(s)">
          <text :class="favIds.includes(s.id) ? 'fav-on' : 'fav-off'">{{ favIds.includes(s.id) ? '★' : '☆' }}</text>
        </view>
      </view>
      <view class="station-meta">
        <text>空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩<text v-if="s.reservedPiles" class="reserved-text"> · 已预约 {{ s.reservedPiles }}</text></text>
        <text class="price">￥{{ s.price }}/度</text>
      </view>
      <view class="station-addr">{{ s.address }}</view>
      <view class="station-ops">
        <button class="btn-plain btn-sm" @click="goPiles(s.id)">查看桩位</button>
        <button class="btn-primary btn-sm" :disabled="s.freePiles === 0" @click="goReserve(s.id)">预约充电</button>
      </view>
    </view>

    <view v-if="filtered.length === 0" class="empty">暂无符合条件的充电站</view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onShow, onHide } from '@dcloudio/uni-app'
import { stationApi, favoriteApi } from '../../api'

const keyword = ref('')
const sort = ref('default')
const list = ref([])
const favIds = ref([])

const sorts = [
  { key: 'default', label: '综合' },
  { key: 'free', label: '空闲优先' },
  { key: 'price', label: '价格最低' },
  { key: 'fast', label: '快充' },
]

const filtered = computed(() => {
  let arr = [...list.value]
  if (sort.value === 'free') arr.sort((a, b) => b.freePiles - a.freePiles)
  else if (sort.value === 'price') arr.sort((a, b) => a.price - b.price)
  else if (sort.value === 'fast') arr = arr.filter(s => s.type === '快充')
  return arr
})

const reload = async () => {
  try {
    const res = await stationApi.list(keyword.value.trim())
    if (res.code === 200) list.value = res.data || []
  } catch (e) { /* 静默 */ }
}

const loadFav = async () => {
  try {
    const res = await favoriteApi.list()
    if (res.code === 200) favIds.value = (res.data || []).map(x => x.id)
  } catch (e) { /* 未登录忽略 */ }
}

const toggleFav = async (s) => {
  const on = favIds.value.includes(s.id)
  const res = on ? await favoriteApi.remove(s.id) : await favoriteApi.add(s.id)
  if (res.code === 200) {
    uni.showToast({ title: on ? '已取消收藏' : '已收藏', icon: 'none' })
    loadFav()
  }
}

const goReserve = (id) => uni.navigateTo({ url: `/pages/reserve/index?stationId=${id}` })
const goPiles = (id) => uni.navigateTo({ url: `/pages/reserve/index?stationId=${id}&showPiles=1` })

let refreshTimer = null
onMounted(() => { reload(); loadFav() })
onShow(() => {
  reload()
  loadFav()
  stopRefresh()
  refreshTimer = setInterval(reload, 15000)
})
onHide(stopRefresh)
onUnmounted(stopRefresh)
function stopRefresh() {
  if (refreshTimer) clearInterval(refreshTimer)
  refreshTimer = null
}
</script>

<style scoped>
.search-bar { display: flex; gap: 16rpx; align-items: center; margin-bottom: 24rpx; }
.search-input { flex: 1; background: #fff; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx; }
.sort-bar { white-space: nowrap; margin-bottom: 24rpx; }
.sort-item {
  display: inline-block; padding: 12rpx 28rpx; margin-right: 16rpx; background: #fff; border-radius: 999rpx;
  font-size: 26rpx; color: #6b7280;
}
.sort-item.active { background: #0ea77b; color: #fff; }
.station-card { padding: 28rpx; }
.station-head { display: flex; justify-content: space-between; align-items: center; }
.station-name { font-size: 30rpx; font-weight: 600; color: #111827; display: flex; gap: 12rpx; align-items: center; }
.fav { font-size: 36rpx; }
.fav-on { color: #f5a623; }
.fav-off { color: #cbd2d9; }
.station-meta { display: flex; justify-content: space-between; margin: 16rpx 0; font-size: 26rpx; color: #6b7280; }
.station-meta .price { color: #f56c6c; font-weight: 600; }
.reserved-text { color: #409eff; }
.station-addr { font-size: 24rpx; color: #9ca3af; margin-bottom: 20rpx; }
.station-ops { display: flex; justify-content: flex-end; gap: 16rpx; }
</style>
