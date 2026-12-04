<template>
  <div class="order-admin">
    <div class="page-header">
      <div><h2>订单管理</h2><p>共 {{ total }} 条订单，可人工核销、取消并退款</p></div>
      <div class="tools">
        <el-input v-model="orderNo" placeholder="订单号搜索" clearable style="width: 190px"
          @keyup.enter="load" @clear="load" />
        <el-select v-model="status" style="width: 140px" @change="load">
          <el-option label="全部状态" value="all" />
          <el-option label="待核销" value="0" />
          <el-option label="充电中" value="1" />
          <el-option label="已完成" value="2" />
          <el-option label="已取消" value="3" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
      </div>
    </div>

    <el-card class="panel" shadow="never">
      <el-table :data="list" v-loading="loading" style="width: 100%">
        <el-table-column prop="orderNo" label="订单号" width="175" />
        <el-table-column label="用户" width="140">
          <template #default="{ row }">
            <div class="uname">{{ row.userName || '-' }}</div>
            <div v-if="row.userPhone" class="uphone">{{ row.userPhone }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="stationName" label="充电站" min-width="170" />
        <el-table-column prop="pileNo" label="桩位" width="90" />
        <el-table-column prop="expectArriveTime" label="预约到达" width="170" />
        <el-table-column label="金额" width="100">
          <template #default="{ row }"><span class="money">￥{{ row.amount }}</span></template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="95">
          <template #default="{ row }">
            <el-tag size="small" :type="['warning','success','info','danger'][row.status]">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240">
          <template #default="{ row }">
            <el-button size="small" @click="openDetail(row)">详情</el-button>
            <el-button v-if="row.status === 0" size="small" type="primary"
              :loading="actionId === row.id" @click="verify(row)">核销</el-button>
            <el-button v-if="row.status === 0 || row.status === 1" size="small" type="danger" plain
              :loading="actionId === row.id" @click="cancel(row)">取消</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无订单" /></template>
      </el-table>

      <el-pagination v-if="total > size" style="margin-top: 16px; justify-content: flex-end"
        layout="total, prev, pager, next" :total="total" :page-size="size"
        v-model:current-page="page" @current-change="load" />
    </el-card>

    <el-dialog v-model="detailDialog" title="订单详情" width="560px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="订单号">{{ current.orderNo }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ current.statusText }}</el-descriptions-item>
        <el-descriptions-item label="用户">{{ current.userName ? current.userName + '（' + current.userPhone + '）' : current.userPhone }}</el-descriptions-item>
        <el-descriptions-item label="桩位">{{ current.pileNo }}</el-descriptions-item>
        <el-descriptions-item label="充电站">{{ current.stationName }}</el-descriptions-item>
        <el-descriptions-item label="充电密码">{{ current.password }}</el-descriptions-item>
        <el-descriptions-item label="预约到达">{{ current.expectArriveTime }}</el-descriptions-item>
        <el-descriptions-item label="预计离场">{{ current.expectLeaveTime }}</el-descriptions-item>
        <el-descriptions-item label="预付金额">￥{{ current.prePayAmount }}</el-descriptions-item>
        <el-descriptions-item label="实际费用">￥{{ current.actualChargeFee }}</el-descriptions-item>
        <el-descriptions-item label="退款金额">￥{{ current.refundAmount }}</el-descriptions-item>
        <el-descriptions-item label="下单时间">{{ current.createTime }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '../../api'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const orderNo = ref('')
const status = ref('all')
const detailDialog = ref(false)
const current = ref({})
const actionId = ref(null)

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.orders({
      orderNo: orderNo.value,
      status: status.value,
      page: page.value,
      size: size.value
    })
    if (res.code === 200) {
      list.value = res.data.list
      total.value = res.data.total
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}

const openDetail = (row) => {
  current.value = row
  detailDialog.value = true
}

const verify = async (row) => {
  try {
    await ElMessageBox.confirm(`确认核销订单 ${row.orderNo} 并开始充电？`, '人工核销',
      { type: 'warning', confirmButtonText: '确认核销' })
  } catch { return }
  if (actionId.value) return
  actionId.value = row.id
  try {
    const res = await adminApi.verifyOrder({ orderId: row.id })
    if (res.code === 200) {
      ElMessage.success('核销成功，订单进入充电中')
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    actionId.value = null
  }
}

const cancel = async (row) => {
  try {
    await ElMessageBox.confirm('取消后预付款将退回用户余额，确认取消该订单？', '取消订单',
      { type: 'warning', confirmButtonText: '确认取消' })
  } catch { return }
  if (actionId.value) return
  actionId.value = row.id
  try {
    const res = await adminApi.cancelOrder(row.id)
    if (res.code === 200) {
      ElMessage.success(`已取消，退款 ￥${res.data.refundAmount}`)
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    actionId.value = null
  }
}

onMounted(load)
</script>

<style scoped>
.order-admin { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.tools { display: flex; gap: 10px; }
.panel { border-radius: var(--radius-lg); }
.money { color: #f56c6c; font-weight: 600; }
.uname { color: var(--text); }
.uphone { font-size: 12px; color: var(--text-muted); }
</style>
