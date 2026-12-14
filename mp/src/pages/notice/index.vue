<template>
  <view>
    <NavBar title="站内通知" />
    <view class="page-pad">
    <view class="bar">
      <button class="btn-plain btn-sm" @click="readAll">全部已读</button>
    </view>

    <view v-for="n in list" :key="n.id" class="card notice" @click="readOne(n)">
      <view class="notice-head">
        <text class="notice-title">{{ n.title }}</text>
        <text v-if="!n.isRead" class="dot"></text>
      </view>
      <view class="notice-content">{{ n.content }}</view>
      <view class="notice-time">{{ n.createTime }}</view>
    </view>
    <view v-if="list.length === 0" class="empty">暂无通知</view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { userApi } from '../../api'

const list = ref([])

const load = async () => {
  try {
    const res = await userApi.notices()
    if (res.code === 200) list.value = res.data.list || []
  } catch (e) { /* 静默 */ }
}

const readOne = async (n) => {
  if (n.isRead) return
  await userApi.readNotice(n.id)
  n.isRead = 1
}
const readAll = async () => {
  await userApi.noticesRead()
  list.value.forEach(n => { n.isRead = 1 })
  uni.showToast({ title: '已全部标记为已读', icon: 'none' })
}

onShow(load)
</script>

<style scoped>
.bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24rpx; }
.bar-title { font-size: 32rpx; font-weight: 700; color: #111827; }
.notice { padding: 28rpx; }
.notice-head { display: flex; justify-content: space-between; align-items: center; }
.notice-title { font-size: 28rpx; font-weight: 600; color: #111827; }
.dot { width: 16rpx; height: 16rpx; border-radius: 50%; background: #f56c6c; }
.notice-content { font-size: 26rpx; color: #6b7280; line-height: 1.6; margin: 14rpx 0; }
.notice-time { font-size: 22rpx; color: #9ca3af; }
</style>
