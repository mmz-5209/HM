<template>
  <view>
    <NavBar title="订单详情" />
    <view class="page-pad">
    <!-- 状态条 -->
    <view class="card status-panel">
      <view class="status-row">
        <text class="tag" :class="statusTag(order.status)">{{ order.statusText }}</text>
        <text class="status-desc">{{ statusDesc(order.status) }}</text>
      </view>
      <view class="pwd-box">
        <view class="pwd-label">充电密码</view>
        <view class="pwd-value">{{ order.password || '------' }}</view>
      </view>
    </view>

    <!-- 预约信息 -->
    <view class="card">
      <view class="card-title">预约信息</view>
      <view class="row"><text class="row-label">充电站</text><text class="row-value">{{ order.stationName }}</text></view>
      <view class="row"><text class="row-label">桩位编号</text><text class="row-value">{{ order.pileNo }}</text></view>
      <view class="row"><text class="row-label">桩型</text><text class="row-value">{{ order.pileType }}</text></view>
      <view class="row"><text class="row-label">预约时长</text><text class="row-value">{{ order.durationHours || '-' }} 小时</text></view>
      <view class="row"><text class="row-label">预约到达</text><text class="row-value">{{ order.expectArriveTime }}</text></view>
      <view class="row"><text class="row-label">预计离场</text><text class="row-value">{{ order.expectLeaveTime }}</text></view>
      <view class="row"><text class="row-label">实际到达</text><text class="row-value">{{ order.actualArriveTime || '未到达' }}</text></view>
      <view class="row"><text class="row-label">实际离场</text><text class="row-value">{{ order.actualLeaveTime || '未离场' }}</text></view>
    </view>

    <!-- 费用明细 -->
    <view class="card">
      <view class="card-title">费用明细</view>
      <view class="fee-row"><text>预付金额</text><text class="v-bold">￥{{ order.prePayAmount }}</text></view>
      <view class="fee-row"><text>实际充电费</text><b class="red">￥{{ order.actualChargeFee }}</b></view>
      <view class="fee-row"><text>退回金额</text><b class="green">￥{{ order.refundAmount }}</b></view>
      <view class="fee-total"><text>本单应付</text><text class="v-bold">￥{{ order.amount }}</text></view>
    </view>

    <!-- 操作 -->
    <view class="ops">
      <button v-if="order.status === 0" class="btn-primary" @click="verifyDialog = true">核销开始充电</button>
      <button v-if="order.status === 1" class="btn-plain" @click="stopCharge">结束充电并结算</button>
      <button v-if="order.status === 0" class="btn-danger" @click="cancel">取消预约</button>
    </view>

    <!-- 核销弹层 -->
    <view v-if="verifyDialog" class="overlay" @click="verifyDialog = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">核销开始充电</view>
        <view class="dialog-tip">请输入订单上的 6 位充电密码，也可留空由后台代为核销。</view>
        <input class="input" v-model="inputPwd" type="number" maxlength="6" placeholder="6 位充电密码" placeholder-class="ph" />
        <view class="dialog-ops">
          <button class="btn-plain" @click="verifyDialog = false">取消</button>
          <button class="btn-primary" :loading="acting" @click="verify">确认核销</button>
        </view>
      </view>
    </view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { orderApi } from '../../api'

const orderId = ref(null)
const order = ref({})
const acting = ref(false)
const verifyDialog = ref(false)
const inputPwd = ref('')

const statusTag = (s) => ['tag-warn', 'tag-green', 'tag-info', 'tag-red'][s] || 'tag-info'
const statusDesc = (s) => {
  if (s === 0) return '请在预约到达时间前 15 分钟内到站，凭密码核销开桩'
  if (s === 1) return '正在充电，结束后按实际时长结算，多余预付款自动退回'
  if (s === 2) return '本次充电已完成，费用已结算'
  return '订单已取消，预付款已退回账户'
}

const loadDetail = async () => {
  try {
    const res = await orderApi.detail(orderId.value)
    if (res.code === 200) order.value = res.data
  } catch (e) { /* 静默 */ }
}

const verify = async () => {
  acting.value = true
  try {
    const payload = inputPwd.value ? { password: inputPwd.value } : { orderId: order.value.id }
    const res = await orderApi.verify(payload)
    if (res.code === 200) {
      uni.showToast({ title: '核销成功，开始充电', icon: 'success' })
      verifyDialog.value = false
      loadDetail()
    }
  } finally { acting.value = false }
}

const stopCharge = () => {
  uni.showModal({
    title: '结束充电', content: '确认结束充电并按实际时长结算？', confirmText: '结束并结算',
    success: async (r) => {
      if (!r.confirm) return
      const res = await orderApi.stop(order.value.id)
      if (res.code === 200) {
        uni.showToast({ title: `实付 ￥${res.data.actualChargeFee}，退款 ￥${res.data.refundAmount}`, icon: 'none' })
        loadDetail()
      }
    },
  })
}

const cancel = () => {
  uni.showModal({
    title: '取消预约', content: '取消后预付款将全额退回账户余额，确认取消？', confirmText: '确认取消', confirmColor: '#f56c6c',
    success: async (r) => {
      if (!r.confirm) return
      const res = await orderApi.cancel(order.value.id)
      if (res.code === 200) {
        uni.showToast({ title: `已取消，退款 ￥${res.data.refundAmount}`, icon: 'none' })
        uni.navigateBack()
      }
    },
  })
}

onLoad((opts) => { orderId.value = opts.id })
onShow(loadDetail)
</script>

<style scoped>
.status-panel { background: #f7fbff; }
.status-row { display: flex; flex-direction: column; gap: 16rpx; }
.status-desc { font-size: 26rpx; color: #6b7280; }
.pwd-box { text-align: center; background: #fff; border: 1rpx dashed #0ea77b; border-radius: 16rpx; padding: 24rpx; margin-top: 24rpx; }
.pwd-label { font-size: 22rpx; color: #6b7280; }
.pwd-value { font-size: 48rpx; font-weight: 700; letter-spacing: 12rpx; color: #0ea77b; }
.fee-total { display: flex; justify-content: space-between; align-items: center; margin-top: 16rpx; }
.fee-total .v-bold { font-size: 32rpx; color: #f56c6c; }
.red { color: #f56c6c; }
.green { color: #67c23a; }
.ops { display: flex; flex-direction: column; gap: 20rpx; margin-top: 8rpx; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 80%; background: #fff; border-radius: 24rpx; padding: 32rpx; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 16rpx; }
.dialog-tip { font-size: 24rpx; color: #6b7280; line-height: 1.6; margin-bottom: 20rpx; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
