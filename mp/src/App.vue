<script setup>
import { onLaunch, onShow } from '@dcloudio/uni-app'

onLaunch(() => {
  // 小程序启动：检查登录态，后续按角色跳转
  console.log('charging-mp launch')
})

onShow(() => {})
</script>

<style lang="scss">
/* 全局基础样式，主题变量见 uni.scss */
page {
  background: #f5f7fa;
  color: #111827;
  font-size: 28rpx;
}
</style>
