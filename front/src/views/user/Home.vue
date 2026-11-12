<template>
  <div class="home">
    <!-- 顶部欢迎条 -->
    <div class="welcome-bar">
      <div class="welcome-text">
        <h2>你好，{{ nickname }}</h2>
        <p>今天适合给爱车补一次电，附近有 {{ freeTotal }} 个空闲快充桩</p>
      </div>
      <div class="welcome-actions">
        <el-button type="primary" @click="$router.push('/station')">立即预约</el-button>
        <el-button @click="$router.push('/profile')">账户充值</el-button>
      </div>
    </div>

    <!-- 四个统计卡片 -->
    <el-row :gutter="18" class="stat-row">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card blue">
          <div class="stat-label">账户余额</div>
          <div class="stat-value">￥{{ user.balance ?? '0.00' }}</div>
          <div class="stat-foot">可用余额，支持随时充值</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card green">
          <div class="stat-label">碳积分</div>
          <div class="stat-value">{{ user.carbonPoints ?? 0 }}</div>
          <div class="stat-foot">每次充电完成 +10 积分</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card orange">
          <div class="stat-label">进行中预约</div>
          <div class="stat-value">{{ chargingCount }}</div>
          <div class="stat-foot">待到达 + 充电中</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card purple">
          <div class="stat-label">充电记录</div>
          <div class="stat-value">{{ doneCount }}</div>
          <div class="stat-foot">累计完成订单</div>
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
                  style="width: 180px" @keyup.enter="loadStations" @clear="loadStations" />
                <el-select v-model="sortBy" size="small" style="width: 130px" @change="sortStations">
                  <el-option label="空闲优先" value="free" />
                  <el-option label="价格从低到高" value="price" />
                  <el-option label="距离最近" value="distance" />
                </el-select>
                <el-button size="small" @click="loadStations">刷新</el-button>
              </div>
            </div>
          </template>

          <div v-loading="loading" class="station-list">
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
                  @click="$router.push(`/reserve/${s.id}`)">预约</el-button>
                <el-button size="small" @click="toggleFavorite(s)">
                  {{ isFavorite(s.id) ? '已收藏' : '收藏' }}
                </el-button>
              </div>
            </div>
            <el-empty v-if="!loading && sortedStations.length === 0" description="没有找到匹配的站点" />
          </div>
        </el-card>
      </el-col>

      <!-- 最近预约 + 快捷功能 -->
      <el-col :xs="24" :lg="9">
        <el-card class="panel" shadow="never">
          <template #header>
            <div class="panel-head">
              <span class="panel-title">最近预约</span>
              <el-link type="primary" :underline="false" @click="$router.push('/orders')">全部订单</el-link>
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
            <div class="quick-item" @click="$router.push('/station')">
              <el-icon :size="22"><Place /></el-icon><span>查充电站</span>
            </div>
            <div class="quick-item" @click="$router.push('/record')">
              <el-icon :size="22"><Tickets /></el-icon><span>充电记录</span>
            </div>
            <div class="quick-item" @click="$router.push('/fault')">
              <el-icon :size="22"><Warning /></el-icon><span>故障报修</span>
            </div>
            <div class="quick-item" @click="$router.push('/favorite')">
              <el-icon :size="22"><Star /></el-icon><span>我的收藏</span>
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
import { Location, Place, Tickets, Warning, Star } from '@element-plus/icons-vue'
import { userApi, stationApi, orderApi, favoriteApi } from '../../api'

const loading = ref(false)
const keyword = ref('')
const sortBy = ref('free')
const user = ref({})
const stations = ref([])
const orders = ref([])
const favorites = ref([])

const nickname = computed(() => user.value.nickname || localStorage.getItem('userName') || '充电用户')

const sortedStations = computed(() => {
  const arr = [...stations.value]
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
  if (isFavorite(s.id)) {
    await favoriteApi.remove(s.id)
    ElMessage.success('已取消收藏')
  } else {
    await favoriteApi.add(s.id)
    ElMessage.success('已收藏')
  }
  const res = await favoriteApi.list()
  favorites.value = res.code === 200 ? res.data : []
}

const loadStations = async () => {
  const res = await stationApi.list(keyword.value)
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

onMounted(loadAll)
</script>

<style scoped>
.home { padding: 4px; }

.welcome-bar {
  display: flex; align-items: center; justify-content: space-between;
  background: linear-gradient(135deg, #409eff 0%, #53a8ff 100%);
  border-radius: 12px; padding: 22px 26px; color: #fff; margin-bottom: 18px;
}
.welcome-text h2 { margin: 0 0 8px; font-size: 22px; font-weight: 600; }
.welcome-text p { margin: 0; font-size: 14px; opacity: 0.9; }
.welcome-actions .el-button { border: none; }

.stat-row { margin-bottom: 4px; }
.stat-card {
  border-radius: 12px; padding: 18px 20px; color: #fff; margin-bottom: 18px;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
}
.stat-card.blue { background: linear-gradient(135deg, #4b8cff, #6aa8ff); }
.stat-card.green { background: linear-gradient(135deg, #23b26d, #46cf8b); }
.stat-card.orange { background: linear-gradient(135deg, #ff8a3d, #ffab63); }
.stat-card.purple { background: linear-gradient(135deg, #8b5cf6, #a78bfa); }
.stat-label { font-size: 13px; opacity: 0.9; }
.stat-value { font-size: 30px; font-weight: 700; margin: 6px 0 4px; }
.stat-foot { font-size: 12px; opacity: 0.85; }

.panel { border-radius: 12px; margin-bottom: 18px; }
.panel-head { display: flex; align-items: center; justify-content: space-between; }
.panel-title { font-size: 16px; font-weight: 600; color: #303133; }
.panel-tools { display: flex; gap: 8px; }

.station-list { max-height: 520px; overflow-y: auto; }
.station-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 0; border-bottom: 1px solid #f2f3f5;
}
.station-name { font-size: 15px; font-weight: 600; color: #303133; display: flex; gap: 8px; align-items: center; }
.station-meta { font-size: 13px; color: #909399; display: flex; gap: 16px; margin: 8px 0; }
.station-meta span { display: inline-flex; align-items: center; gap: 4px; }
.station-main { flex: 1; margin-right: 16px; min-width: 0; }
.station-op { display: flex; flex-direction: column; gap: 8px; }

.recent-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 8px; border-radius: 8px; cursor: pointer; transition: background 0.2s;
}
.recent-item:hover { background: #f5f7fa; }
.recent-name { font-size: 14px; font-weight: 600; color: #303133; }
.recent-sub { font-size: 12px; color: #909399; margin-top: 4px; }
.recent-right { text-align: right; }
.recent-money { font-size: 14px; color: #f56c6c; font-weight: 600; margin-top: 4px; }

.quick-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.quick-item {
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
  height: 82px; background: #f5f7fa; border-radius: 10px; cursor: pointer;
  color: #606266; font-size: 13px; transition: all 0.2s;
}
.quick-item:hover { background: #e8f3ff; color: #409eff; }
</style>
