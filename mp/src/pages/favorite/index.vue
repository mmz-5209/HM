<template>
  <view>
    <NavBar title="我的收藏" />
    <view class="page-pad">
    <view v-for="s in list" :key="s.id" class="card fav-card">
      <view class="station-head">
        <view class="station-name">{{ s.name }}
          <text class="tag" :class="s.type === '快充' ? 'tag-red' : 'tag-green'">{{ s.type }}</text>
        </view>
        <text class="fav-on" @click="remove(s)">★ 已收藏</text>
      </view>
      <view class="station-meta">空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩<text v-if="s.reservedPiles" class="reserved-text"> · 已预约 {{ s.reservedPiles }}</text> · ￥{{ s.price }}/度</view>
      <view class="station-addr">{{ s.address }}</view>
      <view class="station-ops">
        <button class="btn-plain btn-sm" @click="remove(s)">取消收藏</button>
        <button class="btn-primary btn-sm" :disabled="s.freePiles === 0" @click="goReserve(s.id)">预约充电</button>
      </view>
    </view>
    <view v-if="list.length === 0" class="empty">还没有收藏的充电站</view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { favoriteApi } from '../../api'

const list = ref([])

const load = async () => {
  try {
    const res = await favoriteApi.list()
    if (res.code === 200) list.value = res.data || []
  } catch (e) { /* 静默 */ }
}

const remove = async (s) => {
  const res = await favoriteApi.remove(s.id)
  if (res.code === 200) { uni.showToast({ title: '已取消收藏', icon: 'none' }); load() }
}
const goReserve = (id) => uni.navigateTo({ url: `/pages/reserve/index?stationId=${id}` })

onShow(load)
onShow(() => { load() })
</script>

<style scoped>
.station-head { display: flex; justify-content: space-between; align-items: center; }
.station-name { font-size: 28rpx; font-weight: 600; color: #111827; display: flex; gap: 12rpx; align-items: center; }
.fav-on { color: #f5a623; font-size: 24rpx; }
.station-meta { font-size: 26rpx; color: #6b7280; margin: 16rpx 0; }
.reserved-text { color: #409eff; }
.station-addr { font-size: 22rpx; color: #9ca3af; margin-bottom: 20rpx; }
.station-ops { display: flex; justify-content: flex-end; gap: 16rpx; }
</style>
