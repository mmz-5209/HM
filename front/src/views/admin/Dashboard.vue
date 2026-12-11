<template>
  <div class="dashboard-page">
    <!-- 顶部操作栏 -->
    <div class="top-bar">
      <div class="page-title">数据看板</div>
      <el-button type="primary" plain @click="loadAllData">手动刷新</el-button>
      <span class="refresh-tip">每5分钟自动刷新</span>
    </div>

    <!-- 统计卡片行 -->
    <el-row :gutter="16" class="stat-row">
      <!-- 场站统计 -->
      <el-col :span="6">
        <div class="metric-card" @click="router.push('/admin/station?from=dashboard')">
          <div class="metric-icon green"><el-icon><OfficeBuilding /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">场站统计</div>
            <div class="metric-value"><CountUp :value="statData.station.total" /></div>
            <div class="metric-foot"><span class="green">运营中 {{ statData.station.running }}</span> · 停运 {{ statData.station.stop }}</div>
          </div>
        </div>
      </el-col>

      <!-- 充电桩统计 -->
      <el-col :span="6">
        <div class="metric-card" @click="router.push('/admin/piles?from=dashboard')">
          <div class="metric-icon blue"><el-icon><Lightning /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">充电桩统计</div>
            <div class="metric-value"><CountUp :value="statData.pile.total" /></div>
            <div class="metric-foot"><span class="blue">直流快充 {{ statData.pile.fast }}</span> · 交流慢充 {{ statData.pile.slow }}</div>
          </div>
        </div>
      </el-col>

      <!-- 枪状态 -->
      <el-col :span="6">
        <div class="metric-card" @click="router.push('/admin/free-piles?from=dashboard')">
          <div class="metric-icon orange"><el-icon><CircleCheck /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">空闲枪位</div>
            <div class="metric-value green"><CountUp :value="statData.gunStatus.free" /></div>
            <div class="metric-foot"><span class="blue">已预约 {{ statData.gunStatus.reserved || 0 }}</span> · 充电中 {{ statData.gunStatus.charging }} · <span class="red">故障 {{ statData.gunStatus.fault }}</span></div>
          </div>
        </div>
      </el-col>

      <!-- 今日运营 -->
      <el-col :span="6">
        <div class="metric-card" @click="router.push('/admin/finance?from=dashboard')">
          <div class="metric-icon purple"><el-icon><Wallet /></el-icon></div>
          <div class="metric-body">
            <div class="metric-label">今日运营</div>
            <div class="metric-value"><CountUp :value="statData.today.order" /></div>
            <div class="metric-foot">今日电量 {{ statData.today.kwh }} kWh</div>
            <div class="income">今日营收 ￥<CountUp :value="statData.today.income" :decimals="2" /></div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表行 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="16">
        <el-card class="chart-card">
          <div class="chart-header">
            <span class="card-title"><el-icon><TrendCharts /></el-icon> 近7天走势</span>
            <el-radio-group v-model="trendType" size="small" @change="renderTrendChart">
              <el-radio-button label="kwh">电量</el-radio-button>
              <el-radio-button label="order">订单</el-radio-button>
            </el-radio-group>
          </div>
          <div ref="trendChartRef" class="chart-box"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="chart-card">
          <div class="card-title"><el-icon><PieChart /></el-icon> 快慢充占比</div>
          <div ref="pieChartRef" class="chart-box pie-box"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 地图+筛选区域 -->
    <el-card class="map-section">
      <el-row :gutter="16">
        <!-- 地图区域 -->
        <el-col :span="19">
          <div id="admin-map" v-once class="map-container"></div>
        </el-col>

        <!-- 右侧筛选 -->
        <el-col :span="5">
          <div class="filter-panel">
            <div class="filter-title">快捷筛选</div>
            <div class="filter-tags">
              <el-tag
                v-for="tag in statusTags"
                :key="tag.value"
                :type="filterStatus === tag.value ? 'primary' : 'info'"
                @click="filterStatus = tag.value; filterStations()"
                style="cursor: pointer; margin-right: 6px"
              >
                {{ tag.label }}
              </el-tag>
            </div>

            <div class="filter-title" style="margin-top: 20px">筛选条件</div>
            <el-form label-width="80px" size="small">
              <el-form-item label="站点名称">
                <el-input v-model="filterForm.name" placeholder="请输入" clearable />
              </el-form-item>
              <el-form-item label="状态">
                <el-select v-model="filterForm.status" placeholder="请选择" clearable style="width: 100%">
                  <el-option label="运营中" :value="1" />
                  <el-option label="停运" :value="0" />
                </el-select>
              </el-form-item>
              <el-form-item label="充电桩类型">
                <el-select v-model="filterForm.type" placeholder="请选择" clearable style="width: 100%">
                  <el-option label="快充" value="快充" />
                  <el-option label="慢充" value="慢充" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="filterStations">查询</el-button>
                <el-button @click="resetFilter">重置</el-button>
              </el-form-item>
            </el-form>

            <div class="station-list-title">
              站点列表 ({{ filteredStations.length }})
            </div>
            <div class="station-list">
              <div
                v-for="item in filteredStations"
                :key="item.id"
                class="station-item"
                @click="focusStation(item)"
              >
                <div class="station-name">{{ item.name }}</div>
                <div class="station-addr">{{ item.address }}</div>
                <div class="station-status">
                  <el-tag size="small" :type="item.status === 1 ? 'success' : 'info'">
                    {{ item.status === 1 ? '运营中' : '停运' }}
                  </el-tag>
                  <span class="pile-info">
                    空闲{{ item.freePiles }} · 充电{{ item.totalPiles - item.freePiles }} · 故障0
                  </span>
                </div>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import request from '../../utils/request'

const router = useRouter()

const trendChartRef = ref(null)
const pieChartRef = ref(null)
let trendChart = null
let pieChart = null
let map = null
let markers = []

const trendType = ref('kwh')
const statData = ref({
  station: { total: 0, running: 0, stop: 0 },
  pile: { total: 0, fast: 0, slow: 0 },
  gunStatus: { free: 0, charging: 0, fault: 0 },
  today: { order: 0, kwh: 0, income: 0 }
})
const trendData = ref({ days: [], order: [], kwh: [] })
const pieData = ref([])

// 筛选相关
const statusTags = [
  { label: '全部', value: 'all' },
  { label: '运营', value: 1 },
  { label: '停业', value: 0 },
  { label: '在建', value: 2 }
]
const filterStatus = ref('all')
const filterForm = ref({ name: '', status: null, type: '' })
const allStations = ref([])
const filteredStations = ref([])

// 站点经纬度映射
const stationCoords = {
  1: { lng: 106.62, lat: 29.71 },
  2: { lng: 106.46, lat: 29.54 },
  3: { lng: 106.53, lat: 29.59 },
  4: { lng: 106.50, lat: 29.62 },
  5: { lng: 106.58, lat: 29.50 },
  6: { lng: 106.42, lat: 29.58 },
  7: { lng: 106.65, lat: 29.65 }
}

// 加载所有数据
const loadAllData = async () => {
  await loadDashboard()
  await loadTrend()
  await loadPie()
  await loadStations()
}

// 看板统计
const loadDashboard = async () => {
  try {
    const res = await request.get('/stats/dashboard')
    if (res.code === 200) statData.value = res.data
  } catch (e) {
    console.error('看板统计加载失败：', e)
  }
}

// 7天趋势
const loadTrend = async () => {
  try {
    const res = await request.get('/stats/trend-7day')
    if (res.code === 200) {
      trendData.value = res.data
      nextTick(() => renderTrendChart())
    }
  } catch (e) {
    console.error('趋势数据加载失败：', e)
  }
}

// 饼图数据
const loadPie = async () => {
  try {
    const res = await request.get('/stats/pile-rate')
    if (res.code === 200) {
      pieData.value = res.data
      nextTick(() => renderPieChart())
    }
  } catch (e) {
    console.error('占比数据加载失败：', e)
  }
}

// 加载站点列表
const loadStations = async () => {
  try {
    const res = await request.get('/station/list')
    if (res.code === 200) {
      allStations.value = res.data
      filteredStations.value = res.data
      nextTick(() => renderMapMarkers())
    }
  } catch (e) {
    console.error('站点加载失败：', e)
  }
}

// 取站点坐标：优先后端 lng/lat，兜底写死映射
const getCoord = (station) => {
  if (station.lng && station.lat) return { lng: station.lng, lat: station.lat }
  return stationCoords[station.id] || null
}

// 筛选站点
const filterStations = () => {
  let list = [...allStations.value]
  if (filterForm.value.name) {
    list = list.filter(item => item.name.includes(filterForm.value.name))
  }
  if (filterForm.value.status !== null && filterForm.value.status !== '') {
    list = list.filter(item => item.status === filterForm.value.status)
  }
  if (filterForm.value.type) {
    list = list.filter(item => item.type === filterForm.value.type)
  }
  if (filterStatus.value !== 'all') {
    list = list.filter(item => item.status === filterStatus.value)
  }
  filteredStations.value = list
  renderMapMarkers()
  // 查询后地图自动定位到第一条匹配站点
  if (list.length > 0) focusStation(list[0])
}

// 重置筛选
const resetFilter = () => {
  filterForm.value = { name: '', status: null, type: '' }
  filterStatus.value = 'all'
  filteredStations.value = allStations.value
  renderMapMarkers()
}

// 渲染折线图
const renderTrendChart = () => {
  if (!trendChartRef.value) return
  if (!trendChart) trendChart = echarts.init(trendChartRef.value)

  const data = trendType.value === 'kwh' ? trendData.value.kwh : trendData.value.order
  const unit = trendType.value === 'kwh' ? 'kWh' : '单'

  trendChart.setOption({
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.97)',
      borderColor: '#eceef2',
      borderWidth: 1,
      padding: [10, 14],
      textStyle: { color: '#111827', fontSize: 13 },
      axisPointer: { lineStyle: { color: '#0d9469' } },
      extraCssText: 'box-shadow: 0 8px 22px rgba(16,24,40,0.14); border-radius: 10px;'
    },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: {
      type: 'category',
      data: trendData.value.days,
      axisLine: { lineStyle: { color: '#ddd' } }
    },
    yAxis: {
      type: 'value',
      name: unit,
      splitLine: { lineStyle: { color: '#f0f0f0' } }
    },
    series: [{
      data: data,
      type: 'line',
      smooth: true,
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: 'rgba(14, 167, 123, 0.28)' },
        { offset: 1, color: 'rgba(14, 167, 123, 0.04)' }
      ])},
      lineStyle: { color: '#0ea77b', width: 2 },
      itemStyle: { color: '#0ea77b' }
    }]
  })
}

// 渲染饼图
const renderPieChart = () => {
  if (!pieChartRef.value) return
  if (!pieChart) pieChart = echarts.init(pieChartRef.value)

  pieChart.setOption({
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.97)',
      borderColor: '#eceef2',
      borderWidth: 1,
      padding: [10, 14],
      textStyle: { color: '#111827', fontSize: 13 },
      extraCssText: 'box-shadow: 0 8px 22px rgba(16,24,40,0.14); border-radius: 10px;'
    },
    legend: { orient: 'vertical', right: 10, top: 'center' },
    color: ['#0ea77b', '#9ca3af', '#06b6d4', '#f59e0b'],
    series: [{
      type: 'pie',
      radius: ['50%', '75%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: false,
      label: { show: false },
      data: pieData.value
    }]
  })
}

// 初始化地图
const initMap = () => {
  map = new BMap.Map('admin-map')
  const point = new BMap.Point(106.55, 29.56)
  map.centerAndZoom(point, 12)
  map.enableScrollWheelZoom(true)
}

// 渲染地图标记
const renderMapMarkers = () => {
  if (!map) return
  markers.forEach(m => map.removeOverlay(m))
  markers = []

  filteredStations.value.forEach(station => {
    const coord = getCoord(station)
    if (!coord) return

    const point = new BMap.Point(coord.lng, coord.lat)
    const marker = new BMap.Marker(point)
    map.addOverlay(marker)
    markers.push(marker)

    marker.addEventListener('click', () => {
      const content = `
        <div style="padding:8px;min-width:180px">
          <div style="font-weight:600;margin-bottom:6px">${station.name}</div>
          <div style="font-size:12px;color:#666;margin-bottom:4px">${station.address}</div>
          <div style="font-size:12px;color:#666">空闲${station.freePiles}/${station.totalPiles}个桩</div>
        </div>
      `
      const infoWindow = new BMap.InfoWindow(content, { width: 200, height: 80 })
      map.openInfoWindow(infoWindow, point)
    })
  })
}

// 定位站点
const focusStation = (station) => {
  const coord = getCoord(station)
  if (!coord || !map) return
  const point = new BMap.Point(coord.lng, coord.lat)
  map.centerAndZoom(point, 15)
}

onMounted(() => {
  loadAllData()
  setTimeout(() => {
    initMap()
    renderMapMarkers()
  }, 300)

  window.addEventListener('resize', () => {
    trendChart?.resize()
    pieChart?.resize()
  })
})

onUnmounted(() => {
  trendChart?.dispose()
  pieChart?.dispose()
  // 百度地图实例没有 destroy 方法，仅在存在时调用，否则只清理覆盖物，避免抛错打断路由切换
  if (map) {
    if (typeof map.destroy === 'function') map.destroy()
    else if (typeof map.clearOverlays === 'function') map.clearOverlays()
  }
})
</script>

<style scoped>
.dashboard-page {
  width: 100%;
}

.top-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}
.page-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text);
  flex: 1;
}
.refresh-tip {
  font-size: 13px;
  color: var(--text-muted);
}

.stat-row, .chart-row {
  margin-bottom: 16px;
}
.chart-card {
  border-radius: var(--radius-lg);
  border: 1px solid var(--border);
  height: 100%;
  transition: transform 0.2s, box-shadow 0.2s;
}
.chart-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-hover);
}
.card-title {
  font-size: 15px;
  color: var(--text);
  margin-bottom: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
}
.card-title .el-icon { color: var(--brand-1); }
.metric-foot .green { color: var(--ok); }
.metric-foot .blue { color: var(--brand-2); }
.metric-foot .red { color: var(--danger); }
.income {
  font-size: 15px;
  font-weight: 600;
  color: var(--danger);
  margin-top: 6px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.chart-box {
  width: 100%;
  height: 180px;
}
.pie-box { height: 180px; }

.map-section {
  border-radius: var(--radius-lg);
  border: 1px solid var(--border);
}
.map-container {
  width: 100%;
  height: 520px;
  border-radius: var(--radius-md);
  overflow: hidden;
}

.filter-panel {
  padding: 8px 4px;
}
.filter-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 12px;
}
.filter-tags {
  margin-bottom: 8px;
}
.station-list-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin: 20px 0 12px;
}
.station-list {
  max-height: 280px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.station-item {
  padding: 12px;
  background: #f7f9fc;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.2s;
}
.station-item:hover {
  background: #e8f7f2;
}
.station-name {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
}
.station-addr {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
}
.station-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.pile-info {
  font-size: 12px;
  color: var(--text-sub);
}
</style>
