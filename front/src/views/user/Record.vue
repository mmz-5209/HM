<template>
  <div class="record-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>充电记录</h2>
          <p>累计 {{ records.length }} 次充电，共花费 ￥{{ totalCost }}，累计碳积分 {{ totalPoints }}</p>
        </div>
      </div>
      <el-button @click="load">刷新</el-button>
    </div>

    <el-row :gutter="18" class="summary">
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">充电次数</div><div class="sum-val">{{ records.length }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">累计花费</div><div class="sum-val red">￥{{ totalCost }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">获得积分</div><div class="sum-val green">{{ totalPoints }}</div></div>
      </el-col>
    </el-row>

    <el-card class="panel" shadow="never">
      <el-table :data="records" v-loading="loading" style="width: 100%">
        <el-table-column prop="orderNo" label="订单号" width="180" />
        <el-table-column prop="stationName" label="充电站" min-width="180" />
        <el-table-column prop="pileNo" label="桩位" width="100" />
        <el-table-column prop="expectArriveTime" label="预约时间" width="180" />
        <el-table-column label="实际时长" width="110">
          <template #default="{ row }">{{ actualHours(row) }} h</template>
        </el-table-column>
        <el-table-column label="实付金额" width="110">
          <template #default="{ row }"><span class="money">￥{{ row.actualChargeFee }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/order/${row.id}`)">详情</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="还没有已完成的充电记录" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { orderApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const records = ref([])

const totalCost = computed(() =>
  records.value.reduce((n, r) => n + Number(r.actualChargeFee || 0), 0).toFixed(2))
const totalPoints = computed(() => records.value.length * 10)

const actualHours = (row) => {
  if (row.actualArriveTime && row.actualLeaveTime) {
    const ms = new Date(row.actualLeaveTime.replace(/-/g, '/')) - new Date(row.actualArriveTime.replace(/-/g, '/'))
    return Math.max((ms / 3600000).toFixed(1), 0)
  }
  return '-'
}

const load = async () => {
  loading.value = true
  try {
    const res = await orderApi.list('2')
    if (res.code === 200) records.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.record-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.summary { margin-bottom: 4px; }
.sum-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 18px 22px; margin-bottom: 18px; box-shadow: var(--shadow-soft); }
.sum-label { font-size: 13px; color: var(--text-muted); }
.sum-val { font-size: 26px; font-weight: 700; color: var(--text); margin-top: 6px; }
.sum-val.red { color: #f56c6c; }
.sum-val.green { color: #67c23a; }
.panel { border-radius: var(--radius-lg); }
.money { color: #f56c6c; font-weight: 600; }
</style>
