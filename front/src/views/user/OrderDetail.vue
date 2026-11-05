<template>
  <div class="order-detail">
    <el-page-header @back="$router.back()" content="订单详情" />

    <el-card v-if="order" class="order-card">
      <!-- 状态头部 -->
      <div class="status-header">
        <span class="status-text">{{ statusText }}</span>
        <span class="order-no">订单号：{{ order.id }}</span>
      </div>

      <!-- 预约密码（待核销显示） -->
      <div v-if="order.status === 0" class="password-box">
        <div class="label">预约核销密码</div>
        <div class="password">{{ order.password }}</div>
        <div class="tip">到达后输入6位密码启动充电</div>
      </div>

      <!-- 站点信息 -->
      <el-descriptions :column="1" border class="info-section">
        <el-descriptions-item label="充电站点">{{ order.stationName }}</el-descriptions-item>
        <el-descriptions-item label="充电桩位">{{ order.pileNo }}</el-descriptions-item>
        <el-descriptions-item label="预计到达">{{ order.expectArriveTime }}</el-descriptions-item>
        <el-descriptions-item label="预计离开">{{ order.expectLeaveTime }}</el-descriptions-item>
      </el-descriptions>

      <!-- 费用信息 -->
      <el-descriptions :column="1" border class="info-section">
        <el-descriptions-item label="预支付金额">￥{{ order.prePayAmount.toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="实际充电费用" v-if="order.status >= 2">
          ￥{{ order.actualChargeFee.toFixed(2) }}
        </el-descriptions-item>
        <el-descriptions-item label="退费金额" v-if="order.refundAmount > 0">
          <span style="color: #67c23a">￥{{ order.refundAmount.toFixed(2) }}</span>
        </el-descriptions-item>
      </el-descriptions>

      <!-- 操作按钮 -->
      <div class="action-btns">
        <el-button v-if="order.status === 0" type="danger" @click="cancelOrder">取消预约</el-button>
        <el-button v-if="order.status === 0" type="primary" @click="verifyCode">模拟核销充电</el-button>
        <el-button v-if="order.status === 1" type="warning" @click="endCharge">结束充电</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { mockData } from '../../utils/request'
import { calcRefund } from '../../utils/common'

const route = useRoute()
const router = useRouter()
const orderId = route.params.orderId
const order = ref(mockData.orders.find(o => o.id === orderId))

const statusText = computed(() => {
  const map = { 0: '待核销', 1: '充电中', 2: '已完成', 3: '已取消' }
  return map[order.value.status]
})

// 取消订单
const cancelOrder = () => {
  ElMessageBox.confirm('确认取消该预约？费用将原路退回', '提示', {
    confirmButtonText: '确认取消',
    cancelButtonText: '再想想',
    type: 'warning'
  }).then(() => {
    order.value.status = 3
    order.value.refundAmount = order.value.prePayAmount
    ElMessage.success('订单已取消，费用已退回')
  })
}

// 模拟核销
const verifyCode = () => {
  order.value.status = 1
  order.value.actualArriveTime = new Date()
  ElMessage.success('核销成功，充电已启动')
}

// 结束充电（提前离场退费）
const endCharge = () => {
  ElMessageBox.confirm('确认结束充电？将按实际时长结算费用', '提示', {
    confirmButtonText: '确认结束',
    type: 'warning'
  }).then(() => {
    // 模拟实际充电30分钟
    const actualMinutes = 30
    const pricePerMin = 0.02 // 对应单价
    const refund = calcRefund(order.value.prePayAmount, pricePerMin, actualMinutes)

    order.value.status = 2
    order.value.endType = 2 // 用户提前结束
    order.value.actualChargeFee = order.value.prePayAmount - refund
    order.value.refundAmount = refund

    ElMessage.success(`充电已结束，退费${refund.toFixed(2)}元已到账`)
  })
}
</script>

<style scoped>
.order-detail {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}
.order-card { margin-top: 20px; }
.status-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #ebeef5;
}
.status-text { font-size: 20px; color: #409eff; font-weight: bold; }
.order-no { color: #909399; font-size: 12px; }

.password-box {
  text-align: center;
  padding: 30px;
  background: #ecf5ff;
  border-radius: 8px;
  margin-bottom: 20px;
}
.password-box .label { color: #606266; margin-bottom: 10px; }
.password-box .password {
  font-size: 36px;
  font-weight: bold;
  color: #409eff;
  letter-spacing: 8px;
}
.password-box .tip { font-size: 12px; color: #909399; margin-top: 10px; }

.info-section { margin-bottom: 20px; }
.action-btns {
  display: flex;
  gap: 15px;
  margin-top: 20px;
}
.action-btns .el-button { flex: 1; }
</style>
