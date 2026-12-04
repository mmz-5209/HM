<template>
  <div class="fault-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>故障报修</h2>
          <p>发现充电桩异常可直接提交工单，运维人员会在后台处理</p>
        </div>
      </div>
      <el-button @click="load">刷新记录</el-button>
    </div>

    <el-row :gutter="18">
      <el-col :xs="24" :lg="10">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">提交报修</span></template>
          <el-form :model="form" label-width="90px">
            <el-form-item label="选择站点">
              <el-select v-model="form.stationId" placeholder="请选择充电站" style="width: 100%" @change="onStationChange">
                <el-option v-for="s in stations" :key="s.id" :label="s.name" :value="s.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="桩位编号">
              <el-select v-model="form.pileId" placeholder="不选则默认为该站第一个桩" clearable style="width: 100%">
                <el-option v-for="p in piles" :key="p.id" :label="`${p.deviceNo}（${p.statusText}）`" :value="p.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="故障类型">
              <el-select v-model="form.type" style="width: 100%">
                <el-option label="充电异常" value="充电异常" />
                <el-option label="枪头损坏" value="枪头损坏" />
                <el-option label="屏幕故障" value="屏幕故障" />
                <el-option label="无法启动" value="无法启动" />
                <el-option label="其他问题" value="其他问题" />
              </el-select>
            </el-form-item>
            <el-form-item label="问题描述">
              <el-input v-model="form.desc" type="textarea" :rows="4" maxlength="200" show-word-limit
                placeholder="请描述具体现象，例如：插枪后无反应，屏幕显示离线" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width: 100%" :loading="submitting" @click="submit">
                提交报修工单
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="14">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">我的报修记录</span></template>
          <el-table :data="tickets" v-loading="loading" style="width: 100%">
            <el-table-column prop="ticketNo" label="工单号" width="170" />
            <el-table-column prop="stationName" label="站点" min-width="150" />
            <el-table-column prop="type" label="类型" width="100" />
            <el-table-column prop="reportTime" label="提交时间" width="170" />
            <el-table-column prop="statusText" label="状态" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 'done' ? 'success' : row.status === 'processing' ? 'warning' : 'info'">
                  {{ row.statusText }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="desc" label="描述" min-width="160" show-overflow-tooltip />
            <template #empty><el-empty description="暂无报修记录" :image-size="80" /></template>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { stationApi, faultApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const submitting = ref(false)
const stations = ref([])
const piles = ref([])
const tickets = ref([])
const form = ref({ stationId: null, pileId: null, type: '充电异常', desc: '' })

const onStationChange = async (id) => {
  form.value.pileId = null
  const res = await stationApi.piles(id)
  piles.value = res.code === 200 ? res.data : []
}

const load = async () => {
  loading.value = true
  try {
    const [sRes, tRes] = await Promise.all([stationApi.list(), faultApi.list()])
    if (sRes.code === 200) stations.value = sRes.data
    if (tRes.code === 200) tickets.value = tRes.data
  } finally {
    loading.value = false
  }
}

const submit = async () => {
  if (!form.value.stationId) return ElMessage.error('请选择充电站')
  if (!form.value.desc.trim()) return ElMessage.error('请填写问题描述')
  submitting.value = true
  try {
    const res = await faultApi.submit(form.value)
    if (res.code === 200) {
      ElMessage.success(`报修已提交，工单号 ${res.data.ticketNo}`)
      form.value = { stationId: form.value.stationId, pileId: null, type: '充电异常', desc: '' }
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    submitting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.fault-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }
</style>
