<template>
  <div class="map-page">
    <!-- 顶部工具栏 -->
    <div class="map-toolbar">
      <el-input v-model="searchKeyword" placeholder="请输入站点/地址搜索" style="width: 260px" clearable @keyup.enter="searchLocation">
        <template #append>
          <el-button @click="searchLocation">搜索</el-button>
        </template>
      </el-input>
      <el-button @click="locateCurrent">
        <el-icon><Aim /></el-icon>&nbsp;定位
      </el-button>
      <el-button @click="refreshMap">刷新</el-button>
    </div>

    <!-- 地图容器：v-once 告诉 Vue 渲染一次后不再管理内部 DOM（百度地图会自己往里塞东西） -->
    <div id="baidu-map" v-once></div>

    <!-- 右侧站点列表 -->
    <div class="station-panel">
      <div class="panel-title">
        充电站显示
        <span class="panel-sub">共 {{ stationList.length }} 个站点</span>
      </div>
      <div class="station-list" ref="listRef">
        <div
          v-for="(item, index) in stationList"
          :key="item.id"
          class="station-item"
          :data-id="item.id"
          @click="focusStation($event, item)"
        >
          <div class="station-rank">{{ index + 1 }}</div>
          <div class="station-info">
            <div class="station-name">{{ item.name }}</div>
            <div class="station-type">{{ item.type }} · ￥{{ item.price }}/度</div>
            <div class="station-free">空闲 {{ item.freePiles }}/{{ item.totalPiles }} 桩</div>
          </div>
          <el-button size="small" type="primary" @click.stop="goReserve(item.id)">
            预约
          </el-button>
        </div>
        <el-empty v-if="stationList.length === 0" description="暂无站点" :image-size="60" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import request from '../../utils/request'

const router = useRouter()

let map = null
let markers = []
let infoWindow = null

const searchKeyword = ref('')
const stationList = ref([])
const listRef = ref(null)

// 等待百度地图 SDK 加载完成
const waitBMap = () => new Promise((resolve, reject) => {
  if (typeof BMap !== 'undefined') return resolve()
  let tries = 0
  const timer = setInterval(() => {
    tries++
    if (typeof BMap !== 'undefined') { clearInterval(timer); resolve() }
    else if (tries > 50) { clearInterval(timer); reject(new Error('百度地图加载超时')) }
  }, 100)
})

const initMap = async () => {
  try {
    await waitBMap()
  } catch (e) {
    console.error(e)
    return
  }
  // 等 Vue 把 #baidu-map 渲染到 DOM 后再初始化地图
  await new Promise(r => requestAnimationFrame(r))
  map = new BMap.Map('baidu-map')
  map.centerAndZoom(new BMap.Point(106.5516, 29.5630), 11)
  map.enableScrollWheelZoom(true)
  map.addControl(new BMap.NavigationControl())
  map.addControl(new BMap.ScaleControl())
  await loadStations()
}

const loadStations = async () => {
  try {
    const res = await request.get('/station/list')
    if (res.code === 200) {
      stationList.value = res.data
      // 等列表 DOM 渲染完再画标记
      await new Promise(r => requestAnimationFrame(r))
      renderMarkers()
    }
  } catch (e) {
    console.error('加载站点失败', e)
  }
}

const renderMarkers = () => {
  if (!map) return
  markers.forEach(m => { try { map.removeOverlay(m) } catch (e) {} })
  markers = []

  stationList.value.forEach(station => {
    if (!station.lng || !station.lat) return
    const point = new BMap.Point(parseFloat(station.lng), parseFloat(station.lat))
    const marker = new BMap.Marker(point)
    map.addOverlay(marker)
    markers.push(marker)
    marker.addEventListener('click', () => {
      highlightListItem(station.id)
      openInfoWindow(station, point)
    })
  })

  if (markers.length > 0) {
    try { map.setViewport(markers.map(m => m.getPosition())) } catch (e) {}
  }
}

// 直接操作 DOM 高亮列表项，不走 Vue 响应式（避免和百度地图 DOM 冲突）
const highlightListItem = (stationId) => {
  if (!listRef.value) return
  const items = listRef.value.querySelectorAll('.station-item')
  items.forEach(el => el.classList.remove('active'))
  const target = listRef.value.querySelector(`[data-id="${stationId}"]`)
  if (target) target.classList.add('active')
}

const openInfoWindow = (station, point) => {
  if (infoWindow) { try { map.closeInfoWindow() } catch (e) {} }
  const content = `
    <div style="padding:6px 10px;min-width:200px">
      <div style="font-size:15px;font-weight:600;margin-bottom:6px;color:#303133">${station.name}</div>
      <div style="font-size:12px;color:#909399;margin-bottom:4px">${station.address || ''}</div>
      <div style="font-size:12px;color:#606266;margin-bottom:6px">${station.type} · 空闲 ${station.freePiles}/${station.totalPiles} 桩</div>
      <div style="font-size:16px;color:#f56c6c;font-weight:600;margin-bottom:8px">￥${station.price}/度</div>
      <button onclick="window.__reserveStation(${station.id})" style="background:#409eff;color:#fff;border:none;padding:5px 14px;border-radius:4px;cursor:pointer;font-size:13px">立即预约</button>
    </div>`
  infoWindow = new BMap.InfoWindow(content, { width: 240 })
  map.openInfoWindow(infoWindow, point)
}

const focusStation = (event, station) => {
  if (!station.lng || !station.lat) return
  highlightListItem(station.id)
  const point = new BMap.Point(parseFloat(station.lng), parseFloat(station.lat))
  map.centerAndZoom(point, 15)
  openInfoWindow(station, point)
}

const goReserve = (stationId) => {
  router.push(`/reserve/${stationId}`)
}

window.__reserveStation = (id) => {
  router.push(`/reserve/${id}`)
}

const searchLocation = () => {
  if (!searchKeyword.value || !map) return
  const local = new BMap.LocalSearch(map, { renderOptions: { map, autoViewport: true } })
  local.search(searchKeyword.value)
}

const locateCurrent = () => {
  if (!map) return
  const geo = new BMap.Geolocation()
  geo.getCurrentPosition(r => {
    if (geo.getStatus() === 0) map.centerAndZoom(r.point, 14)
  })
}

const refreshMap = () => {
  loadStations()
}

onMounted(() => { initMap() })
onBeforeUnmount(() => {
  if (map) { try { map.destroy() } catch (e) {} }
  delete window.__reserveStation
})
</script>

<style scoped>
.map-page {
  position: relative;
  width: 100%;
  height: calc(100vh - 100px);
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
}

.map-toolbar {
  position: absolute;
  top: 16px;
  left: 16px;
  right: 320px;
  z-index: 10;
  display: flex;
  gap: 10px;
  align-items: center;
}

.map-container {
  width: 100%;
  height: 100%;
}

/* #baidu-map 也需要占满，注意它没有 scoped 的 .map-container class */
#baidu-map {
  width: 100%;
  height: 100%;
}

.station-panel {
  position: absolute;
  top: 0;
  right: 0;
  width: 300px;
  height: 100%;
  background: #fff;
  border-left: 1px solid #e4e7ed;
  z-index: 9;
  overflow-y: auto;
}

.panel-title {
  padding: 16px;
  font-size: 15px;
  font-weight: 600;
  border-bottom: 1px solid #f0f0f0;
  background: #fafafa;
}

.panel-sub {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
  margin-left: 8px;
}

.station-list {
  padding: 8px;
}

.station-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 4px;
}

.station-item:hover,
.station-item.active {
  background: #ecf5ff;
}

.station-rank {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #409eff;
  color: #fff;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.station-info {
  flex: 1;
  min-width: 0;
}

.station-name {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.station-type {
  font-size: 12px;
  color: #909399;
  margin-bottom: 2px;
}

.station-free {
  font-size: 12px;
  color: #67c23a;
}
</style>
