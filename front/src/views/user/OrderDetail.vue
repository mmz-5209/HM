<template>
  <div class="detail-page" v-loading="loading">
    <div class="page-header">
      <div class="header-left">
        <el-button class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>订单详情</h2>
          <p>订单号 {{ order.orderNo || '-' }} · 下单时间 {{ order.createTime || '-' }}</p>
        </div>
      </div>
      <div class="header-ops">
        <el-button v-if="order.status === 0" @click="verifyDialog = true" type="primary">核销开始充电</el-button>
        <el-button v-if="order.status === 1" type="warning" @click="stopCharge">结束充电并结算</el-button>
        <el-button v-if="order.status === 0" type="danger" plain @click="cancel">取消预约</el-button>
      </div>
    </div>

    <!-- 状态条 -->
    <el-card class="panel status-panel" shadow="never">
      <div class="status-main">
        <div class="status-left">
          <el-tag :type="statusType(order.status)" size="large" effect="dark">{{ order.statusText }}</el-tag>
          <div class="status-desc">
            <div v-if="order.status === 0">请在预约到达时间前 15 分钟内到站，凭 6 位密码核销开桩</div>
            <div v-else-if="order.status === 1">正在充电，结束后按实际时长结算，多余预付款自动退回</div>
            <div v-else-if="order.status === 2">本次充电已完成，费用已结算</div>
            <div v-else>订单已取消，预付款已退回账户</div>
          </div>
        </div>
        <div class="pwd-box">
          <div class="pwd-label">充电密码</div>
          <div class="pwd-value">{{ order.password || '------' }}</div>
        </div>
      </div>
    </el-card>

    <el-row :gutter="18">
      <el-col :xs="24" :lg="14">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">预约信息</span></template>
          <el-descriptions :column="2" border size="large">
            <el-descriptions-item label="充电站">{{ order.stationName }}</el-descriptions-item>
            <el-descriptions-item label="桩位编号">{{ order.pileNo }}</el-descriptions-item>
            <el-descriptions-item label="桩型">{{ order.pileType }}</el-descriptions-item>
            <el-descriptions-item label="预约时长">{{ order.durationHours ?? '-' }} 小时</el-descriptions-item>
            <el-descriptions-item label="预约到达">{{ order.expectArriveTime }}</el-descriptions-item>
            <el-descriptions-item label="预计离场">{{ order.expectLeaveTime }}</el-descriptions-item>
            <el-descriptions-item label="实际到达">{{ order.actualArriveTime || '未到达' }}</el-descriptions-item>
            <el-descriptions-item label="实际离场">{{ order.actualLeaveTime || '未离场' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="10">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">费用明细</span></template>
          <div class="fee-row"><span>预付金额</span><b>￥{{ order.prePayAmount }}</b></div>
          <div class="fee-row"><span>实际充电费</span><b class="red">￥{{ order.actualChargeFee }}</b></div>
          <div class="fee-row"><span>退回金额</span><b class="green">￥{{ order.refundAmount }}</b></div>
          <el-divider />
          <div class="fee-total">
            <span>本单应付</span>
            <b>￥{{ order.amount }}</b>
          </div>
        </el-card>

        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">订单进度</span></template>
          <el-steps direction="vertical" :active="stepActive" finish-status="success">
            <el-step title="预约成功" :description="order.createTime" />
            <el-step title="到站核销" :description="order.actualArriveTime || '等待到站'" />
            <el-step title="充电结束" :description="order.actualLeaveTime || '充电中/未开始'" />
          </el-steps>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="verifyDialog" title="核销开始充电" width="420px">
      <el-alert type="info" :closable="false" show-icon
        title="请输入订单上的 6 位充电密码，也可直接点击确认由后台代为核销" style="margin-bottom: 14px" />
      <el-input v-model="inputPwd" placeholder="6 位充电密码" maxlength="6" size="large" />
      <template #footer>
        <el-button @click="verifyDialog = false">取消</el-button>
        <el-button type="primary" :loading="acting" @click="verify">确认核销</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { orderApi } from '../../api'

const route = useRoute()
const router = useRouter()
const goBack = () => { if (window.history.length > 1) router.back(); else router.push('/record') }
const loading = ref(false)
const acting = ref(false)
const order = ref({})
const verifyDialog = ref(false)
const inputPwd = ref('')

const statusType = (s) => (['warning', 'success', 'info', 'danger'][s] || 'info')
const stepActive = computed(() => {
  if (order.value.status === 0) return 1
  if (order.value.status === 1) return 2
  if (order.value.status === 2) return 3
  return 1
})

const loadDetail = async () => {
  loading.value = true
  try {
    const res = await orderApi.detail(route.params.orderId)
    if (res.code === 200) order.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const verify = async () => {
  acting.value = true
  try {
    const payload = inputPwd.value ? { password: inputPwd.value } : { orderId: order.value.id }
    const res = await orderApi.verify(payload)
    if (res.code === 200) {
      ElMessage.success('核销成功，开始充电')
      verifyDialog.value = false
      loadDetail()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    acting.value = false
  }
}

const stopCharge = async () => {
  try {
    await ElMessageBox.confirm('确认结束充电并按实际时长结算？', '结束充电',
      { type: 'warning', confirmButtonText: '结束并结算' })
  } catch { return }
  const res = await orderApi.stop(order.value.id)
  if (res.code === 200) {
    ElMessage.success(`结算完成，实付 ￥${res.data.actualChargeFee}，退款 ￥${res.data.refundAmount}`)
    loadDetail()
  } else {
    ElMessage.error(res.msg)
  }
}

const cancel = async () => {
  try {
    await ElMessageBox.confirm('取消后预付款将全额退回账户余额，确认取消？', '取消预约',
      { type: 'warning', confirmButtonText: '确认取消' })
  } catch { return }
  const res = await orderApi.cancel(order.value.id)
  if (res.code === 200) {
    ElMessage.success(`已取消，退款 ￥${res.data.refundAmount}`)
    router.push('/record')
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(loadDetail)
</script>

<style scoped>
.detail-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.header-ops { display: flex; gap: 10px; }

.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }

.status-panel { background: #f7fbff; }
.status-main { display: flex; justify-content: space-between; align-items: center; }
.status-left { display: flex; flex-direction: column; gap: 10px; }
.status-desc { font-size: 14px; color: var(--text-sub); }
.pwd-box { text-align: center; background: #fff; border: 1px dashed #0ea77b; border-radius: 10px; padding: 12px 24px; }
.pwd-label { font-size: 12px; color: var(--text-muted); }
.pwd-value { font-size: 28px; font-weight: 700; letter-spacing: 6px; color: #0ea77b; }

.fee-row { display: flex; justify-content: space-between; padding: 10px 0; font-size: 14px; color: var(--text-sub); }
.fee-row b { color: var(--text); }
.fee-row .red { color: #f56c6c; }
.fee-row .green { color: #67c23a; }
.fee-total { display: flex; justify-content: space-between; align-items: center; font-size: 16px; }
.fee-total b { font-size: 24px; color: #f56c6c; }
</style>
