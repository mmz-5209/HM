<template>
  <div class="fault-manage">
    <div class="page-header">
      <div><h2>故障工单</h2><p>待处理 {{ pendingCount }} 条，处理完成后故障桩自动复位</p></div>
      <el-select v-model="status" style="width: 150px" @change="load">
        <el-option label="全部工单" value="all" />
        <el-option label="待处理" value="pending" />
        <el-option label="处理中" value="processing" />
        <el-option label="已完成" value="done" />
      </el-select>
    </div>

    <el-card class="panel" shadow="never">
      <el-table :data="list" v-loading="loading" style="width: 100%">
        <el-table-column prop="ticketNo" label="工单号" width="160" />
        <el-table-column prop="stationName" label="站点" min-width="160" />
        <el-table-column prop="pileNo" label="桩位" width="100" />
        <el-table-column prop="type" label="故障类型" width="120" />
        <el-table-column prop="reportUser" label="上报人" width="130" />
        <el-table-column prop="reportTime" label="上报时间" width="170" />
        <el-table-column prop="desc" label="描述" min-width="180" show-overflow-tooltip />
        <el-table-column prop="statusText" label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 'done' ? 'success' : row.status === 'processing' ? 'warning' : 'info'">
              {{ row.statusText }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="170">
          <template #default="{ row }">
            <el-button v-if="row.status === 'pending'" size="small" type="warning" plain
              @click="handle(row, 'processing')">接单</el-button>
            <el-button v-if="row.status !== 'done'" size="small" type="primary"
              @click="handle(row, 'done')">处理完成</el-button>
            <el-button v-else size="small" disabled>已完成</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无故障工单" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const loading = ref(false)
const list = ref([])
const status = ref('all')

const pendingCount = computed(() => list.value.filter(f => f.status !== 'done').length)

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.faults(status.value)
    if (res.code === 200) list.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const handle = async (row, target) => {
  const res = await adminApi.handleFault(row.id, target)
  if (res.code === 200) {
    ElMessage.success(target === 'done' ? '工单已完成，故障桩已复位' : '已接单，处理中')
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(load)
</script>

<style scoped>
.fault-manage { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.panel { border-radius: var(--radius-lg); }
</style>
