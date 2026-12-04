<template>
  <div class="free-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>空闲枪位</h2>
          <p>当前可预约的空闲桩位</p>
        </div>
      </div>
      <el-button @click="load">刷新</el-button>
    </div>

    <el-row :gutter="18" class="summary">
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">空闲桩位</div><div class="sum-val green">{{ freeList.length }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">其中快充</div><div class="sum-val">{{ fastCount }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">其中慢充</div><div class="sum-val blue">{{ slowCount }}</div></div>
      </el-col>
    </el-row>

    <el-card class="panel" shadow="never">
      <el-table :data="freeList" v-loading="loading" style="width: 100%">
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
          <template #default>
            <el-tag size="small" type="success">空闲</el-tag>
          </template>
        </el-table-column>
        <template #empty><el-empty description="当前没有空闲桩位" /></template>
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

const freeList = computed(() => piles.value.filter(p => p.status === 0))
const fastCount = computed(() => freeList.value.filter(p => p.pileType === '快充').length)
const slowCount = computed(() => freeList.value.filter(p => p.pileType === '慢充').length)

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
.free-page { padding: 4px; }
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
.panel { border-radius: var(--radius-lg); }
:deep(.el-table th) { background: #f7f9fc; font-weight: 600; }
</style>
