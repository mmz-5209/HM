<template>
  <div class="order-page">
    <div class="page-header">
      <div>
        <h2>我的订单</h2>
        <p>共 {{ filtered.length }} 条记录，可在此核销、结束充电或取消预约</p>
      </div>
      <el-button type="primary" @click="$router.push('/station')">新建预约</el-button>
    </div>

    <el-card class="panel" shadow="never">
      <el-tabs v-model="activeTab" @tab-change="handleTab">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane label="待核销" name="0" />
        <el-tab-pane label="充电中" name="1" />
        <el-tab-pane label="已完成" name="2" />
        <el-tab-pane label="已取消" name="3" />
      </el-tabs>

      <el-table :data="filtered" v-loading="loading" style="width: 100%" :row-style="{ height: '64px' }">
        <el-table-column prop="orderNo" label="订单号" width="180" />
        <el-table-column prop="stationName" label="充电站" min-width="180" />
        <el-table-column prop="pileNo" label="桩位" width="100" />
        <el-table-column prop="expectArriveTime" label="预约到达" width="170" />
        <el-table-column prop="durationHours" label="时长" width="90">
          <template #default="{ row }">{{ row.durationHours }} 小时</template>
        </el-table-column>
        <el-table-column prop="prePayAmount" label="预付金额" width="110">
          <template #default="{ row }">￥{{ row.prePayAmount }}</template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/order/${row.id}`)">详情</el-button>
            <el-button v-if="row.status === 0" type="primary" size="small"
              @click="$router.push(`/order/${row.id}`)">核销</el-button>
            <el-button v-if="row.status === 0" type="danger" size="small" plain
              @click="cancelOrder(row)">取消</el-button>
            <el-button v-if="row.status === 1" type="warning" size="small"
              @click="stopOrder(row)">结束充电</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无订单" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { orderApi } from '../../api'

const loading = ref(false)
const activeTab = ref('all')
const orders = ref([])

const filtered = computed(() => {
  if (activeTab.value === 'all') return orders.value
  return orders.value.filter(o => String(o.status) === activeTab.value)
})

const statusType = (s) => (['warning', 'success', 'info', 'danger'][s] || 'info')

const loadOrders = async () => {
  loading.value = true
  try {
    const res = await orderApi.list('all')
    if (res.code === 200) orders.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const handleTab = () => {}

const cancelOrder = async (row) => {
  try {
    await ElMessageBox.confirm(
      `取消后预付款将原路退回账户余额，确认取消订单 ${row.orderNo}？`,
      '取消预约',
      { type: 'warning', confirmButtonText: '确认取消' }
    )
  } catch { return }
  const res = await orderApi.cancel(row.id)
  if (res.code === 200) {
    ElMessage.success(`已取消，退款 ￥${res.data.refundAmount}`)
    loadOrders()
  } else {
    ElMessage.error(res.msg)
  }
}

const stopOrder = async (row) => {
  try {
    await ElMessageBox.confirm('结束充电后将按实际充电时长结算，多付部分自动退回余额。', '结束充电',
      { type: 'warning', confirmButtonText: '结束并结算' })
  } catch { return }
  const res = await orderApi.stop(row.id)
  if (res.code === 200) {
    ElMessage.success(`结算完成，实付 ￥${res.data.actualChargeFee}，退款 ￥${res.data.refundAmount}`)
    loadOrders()
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(loadOrders)
</script>

<style scoped>
.order-page { padding: 4px; }
.page-header {
  display: flex; align-items: flex-start; justify-content: space-between;
  margin-bottom: 18px;
}
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: #303133; }
.page-header p { margin: 0; font-size: 13px; color: #909399; }
.panel { border-radius: 12px; }
:deep(.el-table th) { background: #fafafa; font-weight: 600; }
</style>
