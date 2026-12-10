<template>
  <div class="home">
    <!-- 顶部欢迎条 -->
    <div class="welcome-bar">
      <div class="welcome-left">
        <el-avatar :size="48" class="welcome-avatar" :src="user.avatar || userStore.avatar">{{ (nickname || 'U').slice(0, 1) }}</el-avatar>
        <div class="welcome-text">
          <h2>你好，{{ nickname }}</h2>
          <p>今天适合给爱车补一次电，附近有 {{ freeTotal }} 个空闲快充桩</p>
        </div>
      </div>
      <div class="welcome-actions">
        <el-button type="primary" @click="$router.push('/station?from=home')">立即预约</el-button>
        <el-button @click="$router.push('/profile?from=home')">账户充值</el-button>
      </div>
    </div>

    <!-- 四个统计卡片 -->
    <el-row :gutter="18" class="stat-row">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card" @click="$router.push('/profile?from=home')">
          <div class="metric-icon blue"><el-icon><Wallet /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">账户余额</div>
            <div class="metric-value"><CountUp :value="user.balance ?? 0" prefix="￥" :decimals="2" /></div>
            <div class="metric-foot">可用余额，支持随时充值</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card" @click="$router.push('/points?from=home')">
          <div class="metric-icon green"><el-icon><Medal /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">碳积分</div>
            <div class="metric-value"><CountUp :value="user.carbonPoints ?? 0" /></div>
            <div class="metric-foot">每次充电完成 +10 积分</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card" @click="$router.push('/record?from=home')">
          <div class="metric-icon orange"><el-icon><Clock /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">进行中预约</div>
            <div class="metric-value"><CountUp :value="chargingCount" /></div>
            <div class="metric-foot">待到达 + 充电中</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="metric-card" @click="$router.push('/record?from=home')">
          <div class="metric-icon purple"><el-icon><Tickets /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">充电记录</div>
            <div class="metric-value"><CountUp :value="doneCount" /></div>
            <div class="metric-foot">累计完成订单</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="18">
      <!-- 附近充电站 -->
      <el-col :xs="24" :lg="15">
        <el-card class="panel" shadow="never">
          <template #header>
            <div class="panel-head">
              <span class="panel-title">附近充电站</span>
              <div class="panel-tools">
                <el-input v-model="keyword" placeholder="搜索站点名称" clearable size="small"
                  style="width: 180px" @keyup.enter="onSearch" @clear="onSearch" />
                <el-select v-model="sortBy" size="small" style="width: 130px" @change="sortStations">
                  <el-option label="空闲优先" value="free" />
                  <el-option label="价格从低到高" value="price" />
                  <el-option label="距离最近" value="distance" />
                </el-select>
                <el-button size="small" type="primary" @click="onSearch">搜索</el-button>
                <el-button size="small" @click="loadStations">刷新</el-button>
              </div>
            </div>
          </template>

          <div class="station-list">
            <template v-if="loading">
              <div v-for="i in 4" :key="'sk' + i" class="station-skel"><el-skeleton :rows="2" animated /></div>
            </template>
            <template v-else>
              <div v-for="s in sortedStations" :key="s.id" class="station-item">
                <div class="station-main">
                  <div class="station-name">
                    {{ s.name }}
                    <el-tag size="small" :type="s.type === '快充' ? 'danger' : 'success'" effect="plain">
                      {{ s.type }}
                    </el-tag>
                    <el-tag v-if="s.freePiles === 0" size="small" type="info">已满</el-tag>
                  </div>
                  <div class="station-meta">
                    <span><el-icon><Location /></el-icon>{{ s.address }}</span>
                    <span>空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩</span>
                    <span>￥{{ s.price }}/度</span>
                  </div>
                  <el-progress :percentage="s.freeRate" :stroke-width="6"
                    :color="s.freeRate > 50 ? '#67c23a' : s.freeRate > 20 ? '#e6a23c' : '#f56c6c'" />
                </div>
                <div class="station-op">
                  <el-button type="primary" size="small" :disabled="s.freePiles === 0"
                    @click="$router.push(`/reserve/${s.id}?from=home`)">预约</el-button>
                  <el-button size="small" :loading="favLoadingId === s.id" @click="toggleFavorite(s)">
                    {{ isFavorite(s.id) ? '已收藏' : '收藏' }}
                  </el-button>
                </div>
              </div>
              <el-empty v-if="sortedStations.length === 0" description="没有找到匹配的站点" :image-size="80" />
            </template>
          </div>
        </el-card>
      </el-col>

      <!-- 最近预约 + 快捷功能 -->
      <el-col :xs="24" :lg="9">
        <el-card class="panel" shadow="never">
          <template #header>
            <div class="panel-head">
              <span class="panel-title">最近预约</span>
              <el-link type="primary" :underline="false" @click="$router.push('/record')">全部订单</el-link>
            </div>
          </template>

          <div v-loading="loading" class="recent-list">
            <div v-for="o in recentOrders" :key="o.id" class="recent-item"
              @click="$router.push(`/order/${o.id}`)">
              <div class="recent-left">
                <div class="recent-name">{{ o.stationName }}</div>
                <div class="recent-sub">{{ o.pileNo }} · {{ o.expectArriveTime }}</div>
              </div>
              <div class="recent-right">
                <el-tag size="small" :type="statusType(o.status)">{{ o.statusText }}</el-tag>
                <div class="recent-money">￥{{ o.prePayAmount }}</div>
              </div>
            </div>
            <el-empty v-if="!loading && recentOrders.length === 0" description="还没有预约记录" :image-size="70" />
          </div>
        </el-card>

        <el-card class="panel quick" shadow="never">
          <template #header><span class="panel-title">快捷功能</span></template>
          <div class="quick-grid">
            <div class="quick-item" @click="$router.push('/station?from=home')">
              <div class="quick-icon"><el-icon :size="20"><Place /></el-icon></div><span>查充电站</span>
            </div>
            <div class="quick-item" @click="$router.push('/record?from=home')">
              <div class="quick-icon"><el-icon :size="20"><Tickets /></el-icon></div><span>充电记录</span>
            </div>
            <div class="quick-item" @click="$router.push('/fault?from=home')">
              <div class="quick-icon"><el-icon :size="20"><Warning /></el-icon></div><span>故障报修</span>
            </div>
            <div class="quick-item" @click="$router.push('/favorite?from=home')">
              <div class="quick-icon"><el-icon :size="20"><Star /></el-icon></div><span>我的收藏</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Location, Place, Tickets, Warning, Star, Wallet, Medal, Clock } from '@element-plus/icons-vue'
import { userApi, stationApi, orderApi, favoriteApi } from '../../api'
import { userStore } from '../../store/user'

const loading = ref(false)
const keyword = ref('')          // 输入框草稿，不直接触发过滤
const activeKeyword = ref('')    // 点搜索/回车后生效的关键词
const sortBy = ref('free')
const user = ref({})
const stations = ref([])
const orders = ref([])
const favorites = ref([])
const favLoadingId = ref(null)

const nickname = computed(() => user.value.nickname || localStorage.getItem('userName') || '充电用户')

const filteredStations = computed(() => {
  const kw = activeKeyword.value.trim()
  if (!kw) return stations.value
  return stations.value.filter(s => s.name.includes(kw) || (s.address || '').includes(kw))
})
const sortedStations = computed(() => {
  const arr = [...filteredStations.value]
  if (sortBy.value === 'price') return arr.sort((a, b) => a.price - b.price)
  if (sortBy.value === 'distance') return arr.sort((a, b) => (a.distance || 0) - (b.distance || 0))
  return arr.sort((a, b) => b.freePiles - a.freePiles)
})
const freeTotal = computed(() => stations.value.reduce((sum, s) => sum + s.freePiles, 0))
const chargingCount = computed(() => orders.value.filter(o => o.status === 0 || o.status === 1).length)
const doneCount = computed(() => orders.value.filter(o => o.status === 2).length)
const recentOrders = computed(() => orders.value.slice(0, 4))

const statusType = (s) => (['warning', 'success', 'info', 'danger'][s] || 'info')
const isFavorite = (id) => favorites.value.some(f => f.id === id)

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
    favorites.value = res.code === 200 ? res.data : []
  } finally {
    favLoadingId.value = null
  }
}

const loadStations = async () => {
  const res = await stationApi.list('')
  if (res.code === 200) stations.value = res.data
}

const loadAll = async () => {
  loading.value = true
  try {
    const [info, orderRes, favRes] = await Promise.all([
      userApi.info(),
      orderApi.list('all'),
      favoriteApi.list()
    ])
    if (info.code === 200) user.value = info.data
    if (orderRes.code === 200) orders.value = orderRes.data
    if (favRes.code === 200) favorites.value = favRes.data
    await loadStations()
  } finally {
    loading.value = false
  }
}

const sortStations = () => {}

// 点击搜索按钮或回车：才把草稿关键词应用到列表过滤
const onSearch = () => {
  activeKeyword.value = keyword.value.trim()
}

onMounted(loadAll)
</script>

<style scoped>
.home { padding: 4px; }

.welcome-bar {
  position: relative;
  display: flex; align-items: center; justify-content: space-between;
  background: linear-gradient(135deg, #0b3d33 0%, #0d9469 58%, #0891b2 100%);
  border-radius: var(--radius-lg); padding: 28px 32px; color: #fff; margin-bottom: 22px;
  box-shadow: 0 14px 30px rgba(11, 61, 51, 0.28);
  overflow: hidden;
}
.welcome-bar::before {
  content: '';
  position: absolute; right: 40px; top: -70px;
  width: 200px; height: 200px; border-radius: 50%;
  background: rgba(255, 255, 255, 0.10);
}
.welcome-bar::after {
  content: '';
  position: absolute; right: 120px; bottom: -90px;
  width: 160px; height: 160px; border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
}
.welcome-left { position: relative; z-index: 1; display: flex; align-items: center; gap: 16px; }
.welcome-avatar { background: rgba(255, 255, 255, 0.25); font-size: 20px; flex-shrink: 0; }
.welcome-text { position: relative; z-index: 1; }
.welcome-text h2 { margin: 0 0 8px; font-size: 24px; font-weight: 700; letter-spacing: 0.3px; }
.welcome-text p { margin: 0; font-size: 14px; opacity: 0.88; }
.welcome-actions { position: relative; z-index: 1; display: flex; gap: 12px; }
.welcome-actions .el-button { border: none; }
.welcome-actions .el-button--primary { background: #fff; color: var(--brand-1); box-shadow: 0 6px 16px rgba(0,0,0,0.18); }
.welcome-actions .el-button--primary:hover { background: #f0fdf7; color: var(--brand-1); }
.welcome-actions .el-button:not(.el-button--primary) { background: rgba(255,255,255,0.14); color: #fff; border-color: rgba(255,255,255,0.35); }
.welcome-actions .el-button:not(.el-button--primary):hover { background: rgba(255,255,255,0.24); color: #fff; border-color: #fff; }

.stat-row { margin-bottom: 4px; }

.panel { border-radius: var(--radius-lg); margin-bottom: 20px; border: 1px solid var(--border); box-shadow: var(--shadow-soft); }
.panel-head { display: flex; align-items: center; justify-content: space-between; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }
.panel-tools { display: flex; gap: 8px; }

.station-list { max-height: 520px; overflow-y: auto; }
.station-skel { padding: 15px 10px; border-bottom: 1px solid var(--border); }
.station-skel:last-child { border-bottom: none; }
.station-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 15px 10px; border-bottom: 1px solid var(--border);
  border-radius: var(--radius-sm); transition: background 0.2s;
}
.station-item:hover { background: #f7fbf9; }
.station-item:last-child { border-bottom: none; }
.station-name { font-size: 15px; font-weight: 600; color: var(--text); display: flex; gap: 8px; align-items: center; }
.station-meta { font-size: 13px; color: var(--text-muted); display: flex; gap: 16px; margin: 8px 0; }
.station-meta span { display: inline-flex; align-items: center; gap: 4px; }
.station-main { flex: 1; margin-right: 16px; min-width: 0; }
.station-op { display: flex; flex-direction: column; gap: 8px; }

.recent-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 13px 10px; border-radius: var(--radius-sm); cursor: pointer; transition: background 0.2s;
}
.recent-item:hover { background: #f7f9fc; }
.recent-name { font-size: 14px; font-weight: 600; color: var(--text); }
.recent-sub { font-size: 12px; color: var(--text-muted); margin-top: 4px; }
.recent-right { text-align: right; }
.recent-money { font-size: 14px; color: var(--danger); font-weight: 600; margin-top: 4px; }

.quick-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.quick-item {
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px;
  height: 92px; background: #f8fafc; border: 1px solid var(--border); border-radius: var(--radius-md); cursor: pointer;
  color: var(--text-sub); font-size: 13px; transition: all 0.2s;
}
.quick-icon {
  width: 42px; height: 42px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  background: #fff; border: 1px solid var(--border); color: var(--brand-1);
  transition: all 0.2s;
}
.quick-item:hover { background: var(--brand-gradient-soft); color: var(--brand-1); border-color: var(--brand-1); }
.quick-item:hover .quick-icon { background: #fff; }
</style>
