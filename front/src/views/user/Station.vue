<template>
  <div class="station-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>充电站查询</h2>
          <p>共 {{ stations.length }} 个站点，空闲桩 {{ totalFree }} 个</p>
        </div>
      </div>
      <div class="header-tools">
        <el-input v-model="keyword" placeholder="搜索站点名称/地址" clearable style="width: 240px"
          @keyup.enter="onSearch" @clear="onSearch" />
        <el-select v-model="sortBy" style="width: 150px">
          <el-option label="空闲优先" value="free" />
          <el-option label="价格从低到高" value="price" />
          <el-option label="快充优先" value="type" />
        </el-select>
        <el-button type="primary" @click="onSearch">搜索</el-button>
      </div>
    </div>

    <el-row :gutter="18">
      <template v-if="loading">
        <el-col v-for="i in 6" :key="'sk' + i" :xs="24" :sm="12" :lg="8">
          <div class="skeleton-card"><el-skeleton :rows="4" animated /></div>
        </el-col>
      </template>
      <template v-else>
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
              <div class="mini" v-if="s.reservedPiles"><div class="mini-num reserved">{{ s.reservedPiles }}</div><div class="mini-label">已预约</div></div>
              <div class="mini"><div class="mini-num red">￥{{ s.price }}</div><div class="mini-label">每度</div></div>
            </div>

            <el-progress :percentage="s.freeRate" :stroke-width="8"
              :color="s.freeRate > 50 ? '#67c23a' : s.freeRate > 20 ? '#e6a23c' : '#f56c6c'" />

            <div class="card-ops">
              <el-button type="primary" :disabled="s.freePiles === 0" @click="$router.push(`/reserve/${s.id}${route.query.from ? '?from=' + route.query.from : ''}`)">
                {{ s.freePiles === 0 ? '暂无空闲桩' : '立即预约' }}
              </el-button>
              <el-button :loading="favLoadingId === s.id" @click="toggleFavorite(s)">{{ isFavorite(s.id) ? '取消收藏' : '收藏' }}</el-button>
              <el-button @click="openDetail(s)">查看桩位</el-button>
            </div>
          </el-card>
        </el-col>
        <el-col :span="24" v-if="sorted.length === 0">
          <el-empty description="没有找到匹配的充电站" :image-size="80" />
        </el-col>
      </template>
    </el-row>

    <el-dialog v-model="detailDialog" :title="current.name" width="620px">
      <div class="dialog-sub">{{ current.address }} · ￥{{ current.price }}/度 · 开放 {{ current.openTime || '24小时' }}</div>
      <div class="pile-grid">
        <div v-for="p in current.piles" :key="p.id" class="pile-chip"
          :class="{ busy: p.status === 1, reserved: p.status === 4, fault: p.status === 2 || p.status === 3 }">
          <div class="chip-no">{{ p.deviceNo }}</div>
          <div class="chip-status">{{ p.statusText }}</div>
          <div class="chip-power">{{ p.power }}kW</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Location, ArrowLeft } from '@element-plus/icons-vue'
import { stationApi, favoriteApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const keyword = ref('')        // 输入框草稿，不直接触发过滤
const activeKeyword = ref('')  // 点搜索/回车后生效的关键词
const sortBy = ref('free')
const stations = ref([])
const favorites = ref([])
const detailDialog = ref(false)
const current = ref({})
const favLoadingId = ref(null)

const totalFree = computed(() => stations.value.reduce((n, s) => n + s.freePiles, 0))
const filtered = computed(() => {
  const kw = activeKeyword.value.trim()
  if (!kw) return stations.value
  return stations.value.filter(s => s.name.includes(kw) || (s.address || '').includes(kw))
})
const sorted = computed(() => {
  const arr = [...filtered.value]
  if (sortBy.value === 'price') return arr.sort((a, b) => a.price - b.price)
  if (sortBy.value === 'type') return arr.sort((a, b) => (b.type === '快充') - (a.type === '快充'))
  return arr.sort((a, b) => b.freePiles - a.freePiles)
})

// 点击搜索按钮或回车：才把草稿关键词应用到列表过滤
const onSearch = () => {
  activeKeyword.value = keyword.value.trim()
}

const isFavorite = (id) => favorites.value.some(f => f.id === id)

const load = async (silent = false) => {
  if (!silent) loading.value = true
  try {
    const [sRes, fRes] = await Promise.all([stationApi.list(''), favoriteApi.list()])
    if (sRes.code === 200) stations.value = sRes.data
    if (fRes.code === 200) favorites.value = fRes.data
  } finally {
    if (!silent) loading.value = false
  }
}

let refreshTimer
const refreshCurrent = async () => {
  if (!detailDialog.value || !current.value.id) return
  const res = await stationApi.detail(current.value.id)
  if (res.code === 200) current.value = res.data
}

const toggleFavorite = async (s) => {
  if (favLoadingId.value) return
  favLoadingId.value = s.id
  try {
    if (isFavorite(s.id)) {
      await favoriteApi.remove(s.id)
      ElMessage.success('已取消收藏')
    } else {
      await favoriteApi.add(s.id)
      ElMessage.success('已收藏')
    }
    const res = await favoriteApi.list()
    if (res.code === 200) favorites.value = res.data
  } finally {
    favLoadingId.value = null
  }
}

const openDetail = async (s) => {
  try {
    const res = await stationApi.detail(s.id)
    if (res.code === 200) {
      current.value = res.data
      detailDialog.value = true
    } else {
      ElMessage.error(res.msg || '桩位加载失败')
    }
  } catch (e) {
    ElMessage.error('桩位加载失败，请稍后再试')
  }
}

onMounted(() => {
  load()
  refreshTimer = setInterval(() => { load(true); refreshCurrent() }, 15000)
})
onUnmounted(() => clearInterval(refreshTimer))
</script>

<style scoped>
.station-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.header-tools { display: flex; gap: 10px; }

.station-card { border-radius: var(--radius-lg); margin-bottom: 18px; }
.skeleton-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px;
  margin-bottom: 18px;
  box-shadow: var(--shadow-soft);
}
.card-head { display: flex; justify-content: space-between; align-items: center; }
.card-name { font-size: 16px; font-weight: 600; color: var(--text); }
.card-addr { font-size: 13px; color: var(--text-muted); margin: 8px 0 14px; display: flex; align-items: center; gap: 4px; }
.card-stats { display: flex; justify-content: space-around; margin-bottom: 14px; }
.mini { text-align: center; }
.mini-num { font-size: 20px; font-weight: 700; color: #0ea77b; }
.mini-num.green { color: #67c23a; }
.mini-num.reserved { color: #409eff; }
.mini-num.red { color: #f56c6c; font-size: 16px; }
.mini-label { font-size: 12px; color: var(--text-muted); }
.card-ops { display: flex; gap: 8px; margin-top: 16px; }
.card-ops .el-button { flex: 1; margin: 0; }

.dialog-sub { color: var(--text-muted); font-size: 13px; margin-bottom: 14px; }
.pile-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 10px; }
.pile-chip { border: 1px solid var(--border-strong); border-radius: 8px; padding: 10px; text-align: center; }
.pile-chip.busy { background: #fdf6ec; border-color: #f5dab1; }
.pile-chip.reserved { background: #ecf5ff; border-color: #b6d8fb; }
.pile-chip.fault { background: #fef0f0; border-color: #fbc4c4; }
.chip-no { font-weight: 600; color: var(--text); }
.chip-status { font-size: 12px; color: var(--text-muted); margin: 4px 0; }
.chip-power { font-size: 12px; color: #0ea77b; }
</style>
