<template>
  <div class="finance">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div><h2>财务流水</h2><p>充电收入与用户充值统计</p></div>
      </div>
      <el-button type="primary" plain @click="exportCsv"><el-icon style="margin-right: 4px"><Download /></el-icon>导出流水</el-button>
      <el-button @click="load">刷新</el-button>
    </div>

    <el-row :gutter="18">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card">
          <div class="metric-icon blue"><el-icon><Wallet /></el-icon></div>
          <div class="metric-body"><div class="metric-label">累计营收</div><div class="metric-value"><CountUp :value="d.totalIncome" prefix="￥" :decimals="2" /></div></div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card">
          <div class="metric-icon green"><el-icon><TrendCharts /></el-icon></div>
          <div class="metric-body"><div class="metric-label">本月营收</div><div class="metric-value"><CountUp :value="d.monthIncome" prefix="￥" :decimals="2" /></div></div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card">
          <div class="metric-icon orange"><el-icon><Coin /></el-icon></div>
          <div class="metric-body"><div class="metric-label">累计充值</div><div class="metric-value"><CountUp :value="d.totalRecharge" prefix="￥" :decimals="2" /></div></div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card">
          <div class="metric-icon purple"><el-icon><Tickets /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">今日充值</div>
            <div class="metric-value"><CountUp :value="d.todayRechargeCount" suffix=" 笔" /></div>
            <div class="metric-foot">￥<CountUp :value="d.todayRechargeAmount" :decimals="2" /></div>
          </div>
        </div>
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
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Download } from '@element-plus/icons-vue'
import { adminApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从看板卡片进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'dashboard')
const goBack = () => router.push('/admin/dashboard')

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

// 导出全部财物流水为 CSV（订单流水 + 充值流水合并一张表）
const exportCsv = () => {
  const header = ['流水类型', '单号', '用户', '站点/方式', '时间', '金额(元)', '状态']
  const rows = []
  d.value.orderFlow.forEach(o => rows.push(['充电订单', o.orderNo, o.userPhone, o.stationName, o.createTime, o.amount, o.statusText]))
  d.value.rechargeFlow.forEach(r => rows.push(['用户充值', r.flowNo, r.userPhone, r.payType, r.time, r.amount, r.status]))

  const escapeCell = (cell) => `"${String(cell ?? '').replace(/"/g, '""')}"`
  const csv = [header, ...rows].map(r => r.map(escapeCell).join(',')).join('\r\n')
  // 加 BOM 防止 Excel 打开中文乱码
  const blob = new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  const now = new Date()
  const stamp = `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}`
  a.href = url
  a.download = `财物流水_${stamp}.csv`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
  ElMessage.success('流水表已导出')
}

onMounted(load)
</script>

<style scoped>
.finance { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }
.money { color: var(--danger); font-weight: 600; }
</style>
