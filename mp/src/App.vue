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

/* ===== 公共容器与卡片 ===== */
.page-pad { padding: 24rpx; }
.card {
  background: #fff;
  border-radius: 20rpx;
  padding: 28rpx;
  margin-bottom: 24rpx;
}
.card-title { font-size: 30rpx; font-weight: 600; color: #111827; margin-bottom: 20rpx; }

/* ===== 按钮 ===== */
.btn-primary {
  background: #0ea77b; color: #fff; border-radius: 14rpx; font-size: 28rpx;
  height: 80rpx; line-height: 80rpx; padding: 0 32rpx;
}
.btn-plain {
  background: #e8f7f2; color: #0ea77b; border-radius: 14rpx; font-size: 26rpx;
  height: 64rpx; line-height: 64rpx; padding: 0 24rpx;
}
.btn-danger {
  background: #fff; color: #f56c6c; border: 1rpx solid #fbc4c4; border-radius: 14rpx;
  font-size: 26rpx; height: 64rpx; line-height: 64rpx; padding: 0 24rpx;
}
.btn-sm { height: 56rpx; line-height: 56rpx; font-size: 24rpx; border-radius: 12rpx; padding: 0 20rpx; }

/* ===== 标签 ===== */
.tag { font-size: 22rpx; padding: 4rpx 16rpx; border-radius: 8rpx; }
.tag-red { background: #fef0f0; color: #f56c6c; }
.tag-green { background: #e8f7f2; color: #0ea77b; }
.tag-warn { background: #fdf6ec; color: #e6a23c; }
.tag-info { background: #f2f3f5; color: #6b7280; }
.tag-blue { background: #ecf5ff; color: #409eff; }

/* ===== 列表行 / 明细 ===== */
.row { display: flex; justify-content: space-between; align-items: center; padding: 22rpx 0; border-bottom: 1rpx solid #eceef2; }
.row:last-child { border-bottom: none; }
.row-label { color: #6b7280; font-size: 26rpx; }
.row-value { color: #111827; font-size: 26rpx; font-weight: 500; }
.fee-row { display: flex; justify-content: space-between; padding: 16rpx 0; font-size: 26rpx; color: #6b7280; }
.fee-row .v-bold { color: #111827; font-weight: 600; }

/* ===== 表单 ===== */
.field { margin-bottom: 28rpx; }
.input {
  background: #f5f7fa; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx;
}
.ph { color: #9ca3af; }

/* ===== 空状态 ===== */
.empty { text-align: center; color: #9ca3af; font-size: 26rpx; padding: 60rpx 0; }

/* ===== 统计小卡 ===== */
.stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20rpx; }
.stat-card { background: #fff; border-radius: 20rpx; padding: 28rpx; }
.stat-label { font-size: 24rpx; color: #6b7280; }
.stat-value { font-size: 38rpx; font-weight: 700; color: #111827; margin: 12rpx 0 6rpx; }
.stat-foot { font-size: 22rpx; color: #9ca3af; }
</style>
