<template>
  <div class="pile-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>充电桩统计</h2>
          <p>全部桩位与运行状态概览</p>
        </div>
      </div>
      <el-button @click="load">刷新</el-button>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="18" class="summary">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="sum-card"><div class="sum-label">桩位总数</div><div class="sum-val">{{ stats.total }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="sum-card"><div class="sum-label">直流快充</div><div class="sum-val green">{{ stats.fast }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="sum-card"><div class="sum-label">交流慢充</div><div class="sum-val blue">{{ stats.slow }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="sum-card"><div class="sum-label">故障 / 离线</div><div class="sum-val red">{{ stats.abnormal }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="sum-card"><div class="sum-label">已预约</div><div class="sum-val blue">{{ stats.reserved }}</div></div>
      </el-col>
    </el-row>

    <el-card class="panel" shadow="never">
      <div class="filter-bar">
        <el-select v-model="filters.type" placeholder="桩型" clearable size="small" style="width: 130px">
          <el-option label="快充" value="快充" />
          <el-option label="慢充" value="慢充" />
        </el-select>
        <el-select v-model="filters.status" placeholder="状态" clearable size="small" style="width: 130px">
          <el-option label="空闲" :value="0" />
          <el-option label="充电中" :value="1" />
          <el-option label="故障" :value="2" />
          <el-option label="离线" :value="3" />
          <el-option label="已预约" :value="4" />
        </el-select>
      </div>

      <el-table :data="filtered" v-loading="loading" style="width: 100%">
        <el-table-column prop="deviceNo" label="桩位编号" width="150" />
        <el-table-column prop="stationName" label="所属站点" min-width="180" show-overflow-tooltip />
        <el-table-column label="桩型" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.pileType === '快充' ? 'danger' : 'success'" effect="plain">{{ row.pileType }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="功率" width="100">
          <template #default="{ row }">{{ row.power }} kW</template>
        </el-table-column>
        <el-table-column label="单价" width="110">
          <template #default="{ row }">￥{{ row.price }}/度</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="statusMap[row.status]?.type || 'info'">{{ statusMap[row.status]?.text || '未知' }}</el-tag>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无桩位" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { adminApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从看板卡片进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'dashboard')
const goBack = () => router.push('/admin/dashboard')

const loading = ref(false)
const piles = ref([])
const filters = ref({ type: '', status: '' })

const statusMap = {
  0: { text: '空闲', type: 'success' },
  1: { text: '充电中', type: 'warning' },
  2: { text: '故障', type: 'danger' },
  3: { text: '离线', type: 'info' },
  4: { text: '已预约', type: 'primary' }
}

const stats = computed(() => ({
  total: piles.value.length,
  fast: piles.value.filter(p => p.pileType === '快充').length,
  slow: piles.value.filter(p => p.pileType === '慢充').length,
  abnormal: piles.value.filter(p => p.status === 2 || p.status === 3).length,
  reserved: piles.value.filter(p => p.status === 4).length
}))

const filtered = computed(() => {
  return piles.value.filter(p => {
    if (filters.value.type && p.pileType !== filters.value.type) return false
    if (filters.value.status !== '' && filters.value.status !== null && p.status !== filters.value.status) return false
    return true
  })
})

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.piles()
    if (res.code === 200) piles.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.pile-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.summary { margin-bottom: 4px; }
.sum-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 18px 22px; margin-bottom: 18px; box-shadow: var(--shadow-soft); }
.sum-label { font-size: 13px; color: var(--text-muted); }
.sum-val { font-size: 26px; font-weight: 700; color: var(--text); margin-top: 6px; }
.sum-val.green { color: #67c23a; }
.sum-val.blue { color: var(--brand-2); }
.sum-val.red { color: #f56c6c; }
.panel { border-radius: var(--radius-lg); }
.filter-bar { display: flex; gap: 10px; margin-bottom: 14px; }
:deep(.el-table th) { background: #f7f9fc; font-weight: 600; }
</style>
