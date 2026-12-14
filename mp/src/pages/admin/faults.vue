<template>
  <view>
    <NavBar title="工单管理" />
    <view class="page-pad">
    <scroll-view scroll-x class="tabs">
      <view v-for="t in tabs" :key="t.key" class="tab" :class="{ active: status === t.key }" @click="status = t.key; load()">
        {{ t.label }}
      </view>
    </scroll-view>

    <view v-for="f in list" :key="f.id" class="card ticket">
      <view class="ticket-head">
        <view class="ticket-no">{{ f.ticketNo }}</view>
        <text class="tag" :class="statusTag(f.status)">{{ f.statusText }}</text>
      </view>
      <view class="ticket-meta">{{ f.stationName }} · {{ f.pileNo || '-' }} · {{ f.type }}</view>
      <view class="ticket-desc">{{ f.desc }}</view>
      <image v-if="f.imgUrl" class="ticket-img" :src="imgUrl(f.imgUrl)" mode="aspectFill" />
      <view class="ticket-foot">
        <text class="ticket-user">报修人 {{ f.reportUser }}</text>
        <text class="ticket-time">{{ f.reportTime }}</text>
      </view>
      <view class="ops">
        <button v-if="f.status === 'pending'" class="btn-plain btn-sm" @click="handle(f, 'processing')">接单处理</button>
        <button v-if="f.status !== 'done'" class="btn-primary btn-sm" @click="handle(f, 'done')">完结工单</button>
      </view>
    </view>
    <view v-if="list.length === 0" class="empty">暂无工单</view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'
import { apiUrl } from '../../config'

const tabs = [
  { key: 'all', label: '全部' }, { key: 'pending', label: '待处理' },
  { key: 'processing', label: '处理中' }, { key: 'done', label: '已完成' },
]
const status = ref('all')
const list = ref([])

const statusTag = (s) => s === 'done' ? 'tag-green' : s === 'processing' ? 'tag-warn' : 'tag-info'
const imgUrl = (u) => (u && u.startsWith('http') ? u : apiUrl(u))

const load = async () => {
  try {
    const res = await adminApi.faults(status.value === 'all' ? '' : status.value)
    if (res.code === 200) list.value = res.data || []
  } catch (e) { /* 静默 */ }
}

const handle = (f, next) => {
  const label = next === 'processing' ? '接单处理' : '完结工单'
  uni.showModal({
    title: label, content: `确认${label} ${f.ticketNo}？`,
    success: async (r) => {
      if (!r.confirm) return
      const res = await adminApi.handleFault(f.id, next)
      if (res.code === 200) { uni.showToast({ title: '操作成功', icon: 'success' }); load() }
    },
  })
}

onMounted(load)
</script>

<style scoped>
.tabs { white-space: nowrap; margin-bottom: 24rpx; }
.tab { display: inline-block; padding: 12rpx 28rpx; margin-right: 16rpx; background: #fff; border-radius: 999rpx; font-size: 26rpx; color: #6b7280; }
.tab.active { background: #0ea77b; color: #fff; }
.ticket { padding: 28rpx; }
.ticket-head { display: flex; justify-content: space-between; align-items: center; }
.ticket-no { font-size: 24rpx; color: #6b7280; }
.ticket-meta { font-size: 26rpx; font-weight: 600; color: #111827; margin: 16rpx 0 8rpx; }
.ticket-desc { font-size: 24rpx; color: #6b7280; }
.ticket-img { width: 160rpx; height: 160rpx; border-radius: 12rpx; margin-top: 16rpx; }
.ticket-foot { display: flex; justify-content: space-between; font-size: 22rpx; color: #9ca3af; margin: 16rpx 0; }
.ops { display: flex; justify-content: flex-end; gap: 12rpx; }
</style>
