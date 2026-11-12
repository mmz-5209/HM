<template>
  <div class="dashboard" v-loading="loading">
    <div class="page-header">
      <div>
        <h2>数据看板</h2>
        <p>实时运营概览 · 更新时间 {{ updateTime }}</p>
      </div>
      <el-button @click="load">刷新数据</el-button>
    </div>

    <el-row :gutter="18">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card blue"><div class="label">注册用户</div><div class="value">{{ d.userCount }}</div>
          <div class="foot">累计注册人数</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card green"><div class="label">在线桩位</div><div class="value">{{ d.onlinePile }}</div>
          <div class="foot">共 {{ d.totalPile }} 个桩位</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card orange"><div class="label">今日订单</div><div class="value">{{ d.todayOrder }}</div>
          <div class="foot">今日新增预约</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card purple"><div class="label">今日营收</div><div class="value">￥{{ d.todayIncome }}</div>
          <div class="foot">已完成订单收入</div></div>
      </el-col>
    </el-row>

    <el-row :gutter="18">
      <el-col :xs="24" :lg="15">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">近 7 日订单与营收</span></template>
          <div class="chart-area">
            <div class="chart-col" v-for="t in d.trend" :key="t.date">
              <div class="bar-wrap">
                <div class="bar" :style="{ height: barHeight(t.orders) }">
                  <span class="bar-num">{{ t.orders }}</span>
                </div>
              </div>
              <div class="bar-label">{{ t.date }}</div>
            </div>
          </div>
          <el-divider />
          <div class="trend-foot">
            <span>7 日订单总量：{{ trendTotal.orders }} 单</span>
            <span>7 日营收合计：￥{{ trendTotal.income }}</span>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="9">
        <el-card class="panel" shadow="never">
          <template #header>
            <div class="panel-head">
              <span class="panel-title">待处理工单</span>
              <el-link type="primary" :underline="false" @click="$router.push('/admin/fault')">全部</el-link>
            </div>
          </template>
          <div v-for="f in d.pendingFaults" :key="f.id" class="fault-item">
            <div>
              <div class="fault-title">{{ f.stationName }} · {{ f.type }}</div>
              <div class="fault-sub">{{ f.ticketNo }} · {{ f.reportTime }}</div>
            </div>
            <el-tag size="small" type="warning">{{ f.statusText }}</el-tag>
          </div>
          <el-empty v-if="d.pendingFaults && d.pendingFaults.length === 0" description="暂无待处理工单" :image-size="70" />
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel" shadow="never">
      <template #header>
        <div class="panel-head">
          <span class="panel-title">最新订单</span>
          <el-link type="primary" :underline="false" @click="$router.push('/admin/order')">进入订单管理</el-link>
        </div>
      </template>
      <el-table :data="d.recentOrders" style="width: 100%">
        <el-table-column prop="orderNo" label="订单号" width="180" />
        <el-table-column prop="stationName" label="充电站" min-width="180" />
        <el-table-column prop="pileNo" label="桩位" width="100" />
        <el-table-column prop="createTime" label="下单时间" width="180" />
        <el-table-column label="金额" width="110">
          <template #default="{ row }">￥{{ row.amount }}</template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="['warning','success','info','danger'][row.status]">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无订单" :image-size="70" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const loading = ref(false)
const updateTime = ref('')
const d = ref({ userCount: 0, onlinePile: 0, totalPile: 0, todayOrder: 0, todayIncome: 0, trend: [], recentOrders: [], pendingFaults: [] })

const trendTotal = computed(() => ({
  orders: d.value.trend.reduce((n, t) => n + t.orders, 0),
  income: d.value.trend.reduce((n, t) => n + Number(t.income || 0), 0).toFixed(2)
}))

const maxCount = computed(() => Math.max(...d.value.trend.map(t => t.orders), 1))
const barHeight = (n) => `${Math.max((n / maxCount.value) * 160, 6)}px`

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.dashboard()
    if (res.code === 200) {
      d.value = res.data
      updateTime.value = new Date().toLocaleString()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.dashboard { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: #303133; }
.page-header p { margin: 0; font-size: 13px; color: #909399; }

.stat-card { border-radius: 12px; padding: 20px 22px; color: #fff; margin-bottom: 18px; box-shadow: 0 6px 18px rgba(0,0,0,0.08); }
.stat-card.blue { background: linear-gradient(135deg, #4b8cff, #6aa8ff); }
.stat-card.green { background: linear-gradient(135deg, #23b26d, #46cf8b); }
.stat-card.orange { background: linear-gradient(135deg, #ff8a3d, #ffab63); }
.stat-card.purple { background: linear-gradient(135deg, #8b5cf6, #a78bfa); }
.label { font-size: 13px; opacity: 0.9; }
.value { font-size: 30px; font-weight: 700; margin: 6px 0 4px; }
.foot { font-size: 12px; opacity: 0.85; }

.panel { border-radius: 12px; margin-bottom: 18px; }
.panel-head { display: flex; justify-content: space-between; align-items: center; }
.panel-title { font-size: 16px; font-weight: 600; color: #303133; }

.chart-area { display: flex; align-items: flex-end; justify-content: space-around; height: 210px; padding-top: 10px; }
.chart-col { display: flex; flex-direction: column; align-items: center; flex: 1; }
.bar-wrap { height: 170px; display: flex; align-items: flex-end; }
.bar {
  width: 34px; background: linear-gradient(180deg, #66b1ff, #409eff); border-radius: 6px 6px 0 0;
  display: flex; align-items: flex-start; justify-content: center; transition: height 0.3s;
}
.bar-num { color: #fff; font-size: 12px; margin-top: 4px; }
.bar-label { font-size: 12px; color: #909399; margin-top: 8px; }
.trend-foot { display: flex; justify-content: space-around; font-size: 14px; color: #606266; }

.fault-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #f2f3f5; }
.fault-title { font-size: 14px; color: #303133; font-weight: 600; }
.fault-sub { font-size: 12px; color: #909399; margin-top: 4px; }
</style>
