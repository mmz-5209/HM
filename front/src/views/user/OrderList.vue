<template>
  <div class="order-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>我的订单</h2>
          <p>共 {{ filtered.length }} 条记录，可在此核销、结束充电或取消预约</p>
        </div>
      </div>
      <div class="header-tools">
        <el-button :icon="Cpu" @click="openAiRecommend">AI 智能推荐</el-button>
        <el-button type="primary" @click="$router.push('/station')">新建预约</el-button>
      </div>
    </div>

    <el-card class="panel" shadow="never">
      <el-tabs v-model="activeTab" @tab-change="handleTab">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane label="待核销" name="0" />
        <el-tab-pane label="充电中" name="1" />
        <el-tab-pane label="已完成" name="2" />
        <el-tab-pane label="已取消" name="3" />
      </el-tabs>

      <el-table :data="filtered" v-loading="loading" style="width: 100%" :row-style="{ height: '64px' }">
        <el-table-column prop="orderNo" label="订单号" width="180" />
        <el-table-column prop="stationName" label="充电站" min-width="180" />
        <el-table-column prop="pileNo" label="桩位" width="100" />
        <el-table-column prop="expectArriveTime" label="预约到达" width="170" />
        <el-table-column prop="durationHours" label="时长" width="90">
          <template #default="{ row }">{{ row.durationHours }} 小时</template>
        </el-table-column>
        <el-table-column prop="prePayAmount" label="预付金额" width="110">
          <template #default="{ row }">￥{{ row.prePayAmount }}</template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/order/${row.id}`)">详情</el-button>
            <el-button v-if="row.status === 0" type="primary" size="small"
              @click="$router.push(`/order/${row.id}`)">核销</el-button>
            <el-button v-if="row.status === 0" type="danger" size="small" plain
              @click="cancelOrder(row)">取消</el-button>
            <el-button v-if="row.status === 1" type="warning" size="small"
              @click="stopOrder(row)">结束充电</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无订单" /></template>
      </el-table>
    </el-card>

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
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Cpu, Location, Clock, MagicStick } from '@element-plus/icons-vue'
import { orderApi, stationApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const activeTab = ref('all')
const orders = ref([])

const filtered = computed(() => {
  if (activeTab.value === 'all') return orders.value
  return orders.value.filter(o => String(o.status) === activeTab.value)
})

const statusType = (s) => (['warning', 'success', 'info', 'danger'][s] || 'info')

const loadOrders = async () => {
  loading.value = true
  try {
    const res = await orderApi.list('all')
    if (res.code === 200) orders.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const handleTab = () => {}

// ===== AI 智能推荐 =====
const aiDialog = ref(false)
const aiLoading = ref(false)
const stations = ref([])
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

async function loadStations() {
  if (stations.value.length) return
  const res = await stationApi.list('')
  if (res.code === 200) stations.value = res.data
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
    await loadStations()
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
  router.push(`/reserve/${row.id}?from=orders&hours=${durationHours.value}`)
}

const cancelOrder = async (row) => {
  try {
    await ElMessageBox.confirm(
      `取消后预付款将原路退回账户余额，确认取消订单 ${row.orderNo}？`,
      '取消预约',
      { type: 'warning', confirmButtonText: '确认取消' }
    )
  } catch { return }
  const res = await orderApi.cancel(row.id)
  if (res.code === 200) {
    ElMessage.success(`已取消，退款 ￥${res.data.refundAmount}`)
    loadOrders()
  } else {
    ElMessage.error(res.msg)
  }
}

const stopOrder = async (row) => {
  try {
    await ElMessageBox.confirm('结束充电后将按实际充电时长结算，多付部分自动退回余额。', '结束充电',
      { type: 'warning', confirmButtonText: '结束并结算' })
  } catch { return }
  const res = await orderApi.stop(row.id)
  if (res.code === 200) {
    ElMessage.success(`结算完成，实付 ￥${res.data.actualChargeFee}，退款 ￥${res.data.refundAmount}`)
    loadOrders()
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(loadOrders)
</script>

<style scoped>
.order-page { padding: 4px; }
.page-header {
  display: flex; align-items: flex-start; justify-content: space-between;
  margin-bottom: 18px;
}
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.panel { border-radius: var(--radius-lg); }
:deep(.el-table th) { background: #f7f9fc; font-weight: 600; }
.header-tools { display: flex; gap: 10px; }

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
