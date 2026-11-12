<template>
  <div class="station-page">
    <div class="page-header">
      <div>
        <h2>充电站查询</h2>
        <p>共 {{ stations.length }} 个站点，空闲桩 {{ totalFree }} 个</p>
      </div>
      <div class="header-tools">
        <el-input v-model="keyword" placeholder="搜索站点名称/地址" clearable style="width: 240px"
          @keyup.enter="load" @clear="load" />
        <el-select v-model="sortBy" style="width: 150px">
          <el-option label="空闲优先" value="free" />
          <el-option label="价格从低到高" value="price" />
          <el-option label="快充优先" value="type" />
        </el-select>
        <el-button type="primary" @click="load">搜索</el-button>
      </div>
    </div>

    <el-row :gutter="18" v-loading="loading">
      <el-col :xs="24" :sm="12" :lg="8" v-for="s in sorted" :key="s.id">
        <el-card class="station-card" shadow="hover">
          <div class="card-head">
            <div class="card-name">{{ s.name }}</div>
            <el-tag size="small" :type="s.type === '快充' ? 'danger' : 'success'" effect="plain">{{ s.type }}</el-tag>
          </div>
          <div class="card-addr"><el-icon><Location /></el-icon>{{ s.address }}</div>

          <div class="card-stats">
            <div class="mini"><div class="mini-num">{{ s.totalPiles }}</div><div class="mini-label">总桩位</div></div>
            <div class="mini"><div class="mini-num green">{{ s.freePiles }}</div><div class="mini-label">空闲</div></div>
            <div class="mini"><div class="mini-num red">￥{{ s.price }}</div><div class="mini-label">每度</div></div>
          </div>

          <el-progress :percentage="s.freeRate" :stroke-width="8"
            :color="s.freeRate > 50 ? '#67c23a' : s.freeRate > 20 ? '#e6a23c' : '#f56c6c'" />

          <div class="card-ops">
            <el-button type="primary" :disabled="s.freePiles === 0" @click="$router.push(`/reserve/${s.id}`)">
              {{ s.freePiles === 0 ? '暂无空闲桩' : '立即预约' }}
            </el-button>
            <el-button @click="toggleFavorite(s)">{{ isFavorite(s.id) ? '取消收藏' : '收藏' }}</el-button>
            <el-button @click="openDetail(s)">查看桩位</el-button>
          </div>
        </el-card>
      </el-col>
      <el-col :span="24" v-if="!loading && sorted.length === 0">
        <el-empty description="没有找到匹配的充电站" />
      </el-col>
    </el-row>

    <el-dialog v-model="detailDialog" :title="current.name" width="620px">
      <div class="dialog-sub">{{ current.address }} · ￥{{ current.price }}/度 · 开放 {{ current.openTime || '24小时' }}</div>
      <div class="pile-grid">
        <div v-for="p in current.piles" :key="p.id" class="pile-chip"
          :class="{ busy: p.status === 1, fault: p.status >= 2 }">
          <div class="chip-no">{{ p.deviceNo }}</div>
          <div class="chip-status">{{ p.statusText }}</div>
          <div class="chip-power">{{ p.power }}kW</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Location } from '@element-plus/icons-vue'
import { stationApi, favoriteApi } from '../../api'

const loading = ref(false)
const keyword = ref('')
const sortBy = ref('free')
const stations = ref([])
const favorites = ref([])
const detailDialog = ref(false)
const current = ref({})

const totalFree = computed(() => stations.value.reduce((n, s) => n + s.freePiles, 0))
const sorted = computed(() => {
  const arr = [...stations.value]
  if (sortBy.value === 'price') return arr.sort((a, b) => a.price - b.price)
  if (sortBy.value === 'type') return arr.sort((a, b) => (b.type === '快充') - (a.type === '快充'))
  return arr.sort((a, b) => b.freePiles - a.freePiles)
})

const isFavorite = (id) => favorites.value.some(f => f.id === id)

const load = async () => {
  loading.value = true
  try {
    const [sRes, fRes] = await Promise.all([stationApi.list(keyword.value), favoriteApi.list()])
    if (sRes.code === 200) stations.value = sRes.data
    if (fRes.code === 200) favorites.value = fRes.data
  } finally {
    loading.value = false
  }
}

const toggleFavorite = async (s) => {
  if (isFavorite(s.id)) {
    await favoriteApi.remove(s.id)
    ElMessage.success('已取消收藏')
  } else {
    await favoriteApi.add(s.id)
    ElMessage.success('已收藏')
  }
  const res = await favoriteApi.list()
  if (res.code === 200) favorites.value = res.data
}

const openDetail = async (s) => {
  const res = await stationApi.detail(s.id)
  if (res.code === 200) {
    current.value = res.data
    detailDialog.value = true
  }
}

onMounted(load)
</script>

<style scoped>
.station-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: #303133; }
.page-header p { margin: 0; font-size: 13px; color: #909399; }
.header-tools { display: flex; gap: 10px; }

.station-card { border-radius: 12px; margin-bottom: 18px; }
.card-head { display: flex; justify-content: space-between; align-items: center; }
.card-name { font-size: 16px; font-weight: 600; color: #303133; }
.card-addr { font-size: 13px; color: #909399; margin: 8px 0 14px; display: flex; align-items: center; gap: 4px; }
.card-stats { display: flex; justify-content: space-around; margin-bottom: 14px; }
.mini { text-align: center; }
.mini-num { font-size: 20px; font-weight: 700; color: #409eff; }
.mini-num.green { color: #67c23a; }
.mini-num.red { color: #f56c6c; font-size: 16px; }
.mini-label { font-size: 12px; color: #909399; }
.card-ops { display: flex; gap: 8px; margin-top: 16px; }
.card-ops .el-button { flex: 1; margin: 0; }

.dialog-sub { color: #909399; font-size: 13px; margin-bottom: 14px; }
.pile-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 10px; }
.pile-chip { border: 1px solid #dcdfe6; border-radius: 8px; padding: 10px; text-align: center; }
.pile-chip.busy { background: #fdf6ec; border-color: #f5dab1; }
.pile-chip.fault { background: #fef0f0; border-color: #fbc4c4; }
.chip-no { font-weight: 600; color: #303133; }
.chip-status { font-size: 12px; color: #909399; margin: 4px 0; }
.chip-power { font-size: 12px; color: #409eff; }
</style>
