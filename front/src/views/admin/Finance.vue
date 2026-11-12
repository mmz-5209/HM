<template>
  <div class="finance">
    <div class="page-header">
      <div><h2>财务流水</h2><p>充电收入与用户充值统计</p></div>
      <el-button @click="load">刷新</el-button>
    </div>

    <el-row :gutter="18">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card blue"><div class="label">累计营收</div><div class="value">￥{{ d.totalIncome }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card green"><div class="label">本月营收</div><div class="value">￥{{ d.monthIncome }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card orange"><div class="label">累计充值</div><div class="value">￥{{ d.totalRecharge }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card purple"><div class="label">今日充值</div>
          <div class="value">{{ d.todayRechargeCount }} 笔</div>
          <div class="foot">￥{{ d.todayRechargeAmount }}</div></div>
      </el-col>
    </el-row>

    <el-card class="panel" shadow="never">
      <template #header><span class="panel-title">充电订单流水</span></template>
      <el-table :data="d.orderFlow" v-loading="loading" style="width: 100%">
        <el-table-column prop="orderNo" label="订单号" width="175" />
        <el-table-column prop="userPhone" label="用户" width="130" />
        <el-table-column prop="stationName" label="站点" min-width="160" />
        <el-table-column prop="createTime" label="时间" width="170" />
        <el-table-column label="实收" width="100">
          <template #default="{ row }"><span class="money">￥{{ row.amount }}</span></template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="95">
          <template #default="{ row }">
            <el-tag size="small" :type="['warning','success','info','danger'][row.status]">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无订单流水" :image-size="70" /></template>
      </el-table>
    </el-card>

    <el-card class="panel" shadow="never">
      <template #header><span class="panel-title">用户充值流水</span></template>
      <el-table :data="d.rechargeFlow" style="width: 100%">
        <el-table-column prop="flowNo" label="流水号" width="175" />
        <el-table-column prop="userPhone" label="用户" width="140" />
        <el-table-column prop="payType" label="支付方式" width="130" />
        <el-table-column prop="time" label="时间" width="180" />
        <el-table-column label="金额" width="110">
          <template #default="{ row }"><span class="money">￥{{ row.amount }}</span></template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" />
        <template #empty><el-empty description="暂无充值流水" :image-size="70" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const loading = ref(false)
const d = ref({ totalIncome: 0, monthIncome: 0, totalRecharge: 0, todayRechargeCount: 0, todayRechargeAmount: 0, orderFlow: [], rechargeFlow: [] })

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.finance()
    if (res.code === 200) d.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.finance { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: #303133; }
.page-header p { margin: 0; font-size: 13px; color: #909399; }
.stat-card { border-radius: 12px; padding: 20px 22px; color: #fff; margin-bottom: 18px; box-shadow: 0 6px 18px rgba(0,0,0,0.08); }
.stat-card.blue { background: linear-gradient(135deg, #4b8cff, #6aa8ff); }
.stat-card.green { background: linear-gradient(135deg, #23b26d, #46cf8b); }
.stat-card.orange { background: linear-gradient(135deg, #ff8a3d, #ffab63); }
.stat-card.purple { background: linear-gradient(135deg, #8b5cf6, #a78bfa); }
.label { font-size: 13px; opacity: 0.9; }
.value { font-size: 28px; font-weight: 700; margin-top: 6px; }
.foot { font-size: 12px; opacity: 0.85; margin-top: 4px; }
.panel { border-radius: 12px; margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: #303133; }
.money { color: #f56c6c; font-weight: 600; }
</style>
