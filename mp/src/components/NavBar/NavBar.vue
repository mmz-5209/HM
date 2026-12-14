<template>
  <view class="navbar">
    <view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
    <view class="nav-bar">
      <view v-if="showBack" class="back-btn" @click="goBack">
        <text class="back-icon">‹</text>
      </view>
      <view class="nav-title">{{ title }}</view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  title: { type: String, default: '' },
  showBack: { type: Boolean, default: true }
})

const sys = uni.getSystemInfoSync()
const statusBarHeight = ref(sys.statusBarHeight || 20)

const goBack = () => {
  const pages = getCurrentPages()
  if (pages.length > 1) {
    uni.navigateBack()
  } else {
    uni.switchTab({ url: '/pages/home/home' })
  }
}
</script>

<style scoped>
.navbar { background: #0ea77b; }
.status-bar { width: 100%; }
.nav-bar { height: 88rpx; display: flex; align-items: center; position: relative; }
.back-btn { width: 88rpx; height: 88rpx; display: flex; align-items: center; justify-content: center; }
.back-icon { color: #fff; font-size: 56rpx; line-height: 1; margin-top: -6rpx; }
.nav-title {
  flex: 1; text-align: center; color: #fff; font-size: 32rpx; font-weight: 600;
  padding-right: 88rpx; white-space: nowrap; overflow: hidden;
}
</style>
