<template>
  <view class="support-fab" @click="goSupport">
    <view class="fab-circle">
      <text class="fab-icon">🎧</text>
      <text class="fab-text">客服</text>
    </view>
  </view>
</template>

<script setup>
const goSupport = () => uni.navigateTo({ url: '/pages/support/index' })
</script>

<style scoped>
.support-fab {
  position: fixed;
  right: 24rpx;
  bottom: 180rpx;
  z-index: 30;
}
.fab-circle {
  width: 108rpx;
  height: 108rpx;
  border-radius: 50%;
  background: linear-gradient(145deg, #16b98a, #0a9d72);
  box-shadow: 0 10rpx 30rpx rgba(10, 157, 114, 0.45);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #fff;
}
.fab-icon {
  font-size: 40rpx;
  line-height: 1;
}
.fab-text {
  font-size: 22rpx;
  margin-top: 6rpx;
  letter-spacing: 2rpx;
}
</style>
