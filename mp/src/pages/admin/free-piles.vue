<template>
  <view>
    <NavBar title="空闲桩位" />
    <view class="page-pad">
    <view class="summary">
      <view class="sum-card"><view class="sum-label">空闲桩位</view><view class="sum-val green">{{ freeList.length }}</view></view>
      <view class="sum-card"><view class="sum-label">桩位总数</view><view class="sum-val">{{ total }}</view></view>
    </view>

    <view v-for="p in freeList" :key="p.id" class="card pile-card">
      <view class="pile-head">
        <view class="pile-no">{{ p.deviceNo }}</view>
        <view class="pile-type">{{ p.pileType }} · {{ p.power }}kW · ￥{{ p.price }}/度</view>
      </view>
      <view class="pile-station">{{ stationName(p.stationId) }}</view>
    </view>
    <view v-if="freeList.length === 0" class="empty">当前没有空闲桩位</view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'

const list = ref([])
const stationMap = ref({})
const total = ref(0)
const freeList = ref([])

const stationName = (id) => stationMap.value[id] || '站点 #' + id

const load = async () => {
  try {
    const [pRes, sRes] = await Promise.all([adminApi.piles(), adminApi.stations('')])
    if (pRes.code === 200) {
      list.value = pRes.data || []
      total.value = list.value.length
      freeList.value = list.value.filter(p => p.status === 0)
    }
    if (sRes.code === 200) {
      const m = {}
      ;(sRes.data || []).forEach(s => { m[s.id] = s.name })
      stationMap.value = m
    }
  } catch (e) { /* 静默 */ }
}

onMounted(load)
</script>

<style scoped>
.summary { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16rpx; margin-bottom: 24rpx; }
.sum-card { background: #fff; border-radius: 20rpx; padding: 28rpx; text-align: center; }
.sum-label { font-size: 24rpx; color: #6b7280; }
.sum-val { font-size: 38rpx; font-weight: 700; margin-top: 10rpx; }
.sum-val.green { color: #0ea77b; }
.pile-card { padding: 28rpx; }
.pile-head { display: flex; justify-content: space-between; align-items: center; }
.pile-no { font-size: 28rpx; font-weight: 600; color: #111827; }
.pile-type { font-size: 24rpx; color: #6b7280; }
.pile-station { font-size: 22rpx; color: #9ca3af; margin-top: 10rpx; }
</style>
