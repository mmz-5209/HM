<template>
  <div class="so-page">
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
        <el-button :icon="Cpu" @click="openAiRecommend">AI 智能推荐</el-button>
        <el-button type="primary" @click="onSearch">搜索</el-button>
      </div>
    </div>

    <el-row :gutter="18">
      <template v-if="stationLoading">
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
              <el-button type="primary" :disabled="s.freePiles === 0"
                @click="$router.push(`/reserve/${s.id}${route.query.from ? '?from=' + route.query.from : ''}`)">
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

    <!-- AI 智能推荐充电桩弹窗 -->
    <el-dialog v-model="aiDialog" width="920px" class="ai-dialog" :close-on-click-modal="false">
      <template #header>
        <div class="ai-title">
          <el-icon class="ai-title-icon"><Cpu /></el-icon>
          <span>AI 智能推荐充电桩</span>
        </div>
      </template>

      <div class="ai-filter">
        <div class="filter-item">
          <el-icon><Location /></el-icon>
          <span class="filter-label">当前位置：</span>
          <span>经度 {{ curPos.lng.toFixed(4) }}，纬度 {{ curPos.lat.toFixed(4) }}</span>
        </div>
        <div class="filter-item">
          <el-icon><Clock /></el-icon>
          <span class="filter-label">预计充电时长：</span>
          <el-input-number v-model="durationHours" :min="1" :max="6" :step="1" size="small" style="width: 120px" />
          <span>小时</span>
        </div>
        <el-button type="primary" :icon="MagicStick" :loading="aiLoading" @click="runRecommend">智能排序</el-button>
      </div>

      <el-table :data="recommendList" v-loading="aiLoading" style="width: 100%" :row-style="{ height: '72px' }">
        <el-table-column label="排名" width="70" align="center">
          <template #default="{ row, $index }">
            <span class="rank-badge" :class="rankClass($index)">{{ $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="充电桩信息" min-width="190">
          <template #default="{ row }">
            <div class="rec-no">{{ String(row.id).padStart(3, '0') }}</div>
            <div class="rec-name">
              <el-icon><Location /></el-icon>{{ row.name }}
            </div>
          </template>
        </el-table-column>
        <el-table-column label="综合评分" width="100" align="center">
          <template #default="{ row }">
            <span class="rec-score">{{ row.total }}</span>
          </template>
        </el-table-column>
        <el-table-column label="推荐理由" min-width="170">
          <template #default="{ row }">
            <el-tag class="rec-reason" effect="plain" size="small">{{ row.reason }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="距离得分" min-width="150">
          <template #default="{ row }">
            <div class="score-text dist">{{ row.dist }} 公里</div>
            <el-progress :percentage="row.distScore" :stroke-width="7" :color="barColor(row.distScore)" />
          </template>
        </el-table-column>
        <el-table-column label="价格得分" min-width="140">
          <template #default="{ row }">
            <div class="score-text price">￥{{ row.price }}/度</div>
            <el-progress :percentage="row.priceScore" :stroke-width="7" color="#67c23a" />
          </template>
        </el-table-column>
        <el-table-column label="功率得分" min-width="140">
          <template #default="{ row }">
            <div class="score-text power">{{ row.power }}kW</div>
            <el-progress :percentage="row.powerScore" :stroke-width="7" color="#67c23a" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90" align="center">
          <template #default="{ row }">
            <el-button type="primary" size="small" :disabled="row.freePiles === 0" @click="chooseStation(row)">选择</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无可推荐站点" :image-size="70" /></template>
      </el-table>

      <div class="ai-footnote">* 算法结果基于距离、价格、功率、空闲桩位等多维度加权综合评分</div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Cpu, Location, Clock, MagicStick } from '@element-plus/icons-vue'
import { stationApi, favoriteApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

// ===== 站点列表 =====
const stationLoading = ref(false)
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

const onSearch = () => { activeKeyword.value = keyword.value.trim() }
const isFavorite = (id) => favorites.value.some(f => f.id === id)

const loadStationsAndFav = async (silent = false) => {
  if (!silent) stationLoading.value = true
  try {
    const [sRes, fRes] = await Promise.all([stationApi.list(''), favoriteApi.list()])
    if (sRes.code === 200) stations.value = sRes.data
    if (fRes.code === 200) favorites.value = fRes.data
  } finally {
    if (!silent) stationLoading.value = false
  }
}

// 桩位状态是共享的：其他用户预约后，停留在本页的人也要看到最新状态
let refreshTimer = null
const refreshPileStates = async () => {
  await loadStationsAndFav(true)
  if (!detailDialog.value || !current.value?.id) return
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

// ===== AI 智能推荐（复用站点列表数据）=====
const aiDialog = ref(false)
const aiLoading = ref(false)
const recommendList = ref([])
const durationHours = ref(2)
// 默认定位重庆解放碑一带，浏览器定位成功后再覆盖
const curPos = ref({ lng: 106.5516, lat: 29.5630 })

const clamp = (v, min = 0, max = 100) => Math.min(max, Math.max(min, v))

function haversine(lng1, lat1, lng2, lat2) {
  if (lng1 == null || lat1 == null || lng2 == null || lat2 == null) return 999
  const R = 6371, toR = d => d * Math.PI / 180
  const dLat = toR(lat2 - lat1), dLng = toR(lng2 - lng1)
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toR(lat1)) * Math.cos(toR(lat2)) * Math.sin(dLng / 2) ** 2
  return 2 * R * Math.asin(Math.sqrt(a))
}

function distScoreOf(d) {
  if (d <= 3) return 100
  if (d <= 10) return 100 - (d - 3) / 7 * 40
  return clamp(100 - (d - 10) / 20 * 80, 20, 100)
}

function buildReason(s, priceScore) {
  const parts = []
  if (priceScore >= 80) parts.push(`价格优惠￥${s.price}/度`)
  parts.push(`${s.type}${s.power}kW`)
  if (s.freeRate >= 80) parts.push('空闲充足')
  return parts.slice(0, 2).join(' · ')
}

function computeRecommend() {
  const list = stations.value.map(s => {
    const dist = haversine(curPos.value.lng, curPos.value.lat, s.lng, s.lat)
    const distScore = Math.round(distScoreOf(dist))
    const priceScore = Math.round(clamp((1.5 - (s.price || 1.2)) / 0.5 * 100))
    const powerScore = Math.round(clamp(((s.power || 0) - 7) / (120 - 7) * 100))
    const freeScore = s.freeRate || 0
    const total = (distScore * 0.35 + priceScore * 0.25 + powerScore * 0.25 + freeScore * 0.15).toFixed(1)
    return { ...s, dist: dist.toFixed(1), distScore, priceScore, powerScore, total, reason: buildReason(s, priceScore) }
  })
  list.sort((a, b) => b.total - a.total)
  recommendList.value = list
}

async function runRecommend() {
  aiLoading.value = true
  try {
    if (!stations.value.length) await loadStationsAndFav()
    // 模拟算法加权计算耗时
    await new Promise(r => setTimeout(r, 500))
    computeRecommend()
  } finally {
    aiLoading.value = false
  }
}

function openAiRecommend() {
  aiDialog.value = true
  // 尝试浏览器定位，失败沿用默认坐标
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      pos => { curPos.value = { lng: pos.coords.longitude, lat: pos.coords.latitude } },
      () => {}
    )
  }
  runRecommend()
}

function rankClass(i) {
  return ['rank-1', 'rank-2', 'rank-3'][i] || 'rank-n'
}

function barColor(score) {
  if (score >= 70) return '#67c23a'
  if (score >= 40) return '#409eff'
  return '#e6a23c'
}

function chooseStation(row) {
  aiDialog.value = false
  router.push(`/reserve/${row.id}?from=station&hours=${durationHours.value}`)
}

onMounted(() => {
  loadStationsAndFav()
  refreshTimer = setInterval(refreshPileStates, 15000)
})
onUnmounted(() => clearInterval(refreshTimer))
</script>

<style scoped>
.so-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.header-tools { display: flex; gap: 10px; }

/* 站点卡片 */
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

/* AI 智能推荐弹窗 */
.ai-title { display: flex; align-items: center; gap: 8px; font-size: 17px; font-weight: 600; color: var(--text); }
.ai-title-icon { font-size: 20px; color: #0ea77b; }
.ai-filter { display: flex; align-items: center; gap: 22px; background: #f7f9fc; border-radius: 10px; padding: 14px 16px; margin-bottom: 16px; flex-wrap: wrap; }
.filter-item { display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--text-sub); }
.filter-label { color: var(--text-muted); }
.rec-no { font-size: 14px; font-weight: 700; color: var(--text); }
.rec-name { font-size: 13px; color: var(--text-sub); display: flex; align-items: center; gap: 4px; margin-top: 3px; }
.rec-score { font-size: 20px; font-weight: 700; color: #67c23a; }
.rec-reason { border-color: #b7eb8a; background: #f0f9eb; color: #529b2e; }
.score-text { font-size: 12px; margin-bottom: 4px; }
.score-text.dist { color: #409eff; }
.score-text.price { color: #f56c6c; }
.score-text.power { color: #e6a23c; }
.rank-badge { width: 24px; height: 24px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 600; }
.rank-1 { background: #fde2e2; color: #f56c6c; }
.rank-2 { background: #eef1f6; color: #606266; }
.rank-3 { background: #e8f7f2; color: #0ea77b; }
.rank-n { background: #f2f3f5; color: #909399; }
.ai-footnote { margin-top: 12px; font-size: 12px; color: var(--text-muted); }
</style>
