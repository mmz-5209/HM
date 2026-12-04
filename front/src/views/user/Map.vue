<template>
  <div class="map-page">
    <!-- 顶部工具栏 -->
    <div class="map-toolbar">
      <el-input v-model="searchKeyword" placeholder="请输入站点/地址搜索" style="width: 260px" clearable
        @keyup.enter="searchLocation" @clear="onClearSearch">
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

      <!-- 就近推荐：距离最近的前 3 个 -->
      <div class="recommend" v-if="recommended.length">
        <div class="recommend-title">
          就近推荐
          <span class="recommend-sub">{{ myPos ? '按当前位置' : '按地图中心' }}估算</span>
        </div>
        <div
          v-for="(item, index) in recommended"
          :key="'r' + item.id"
          class="station-item recommend-item"
          @click="focusStation($event, item)"
        >
          <div class="station-rank hot">{{ index + 1 }}</div>
          <div class="station-info">
            <div class="station-name">{{ item.name }}</div>
            <div class="station-type">{{ item.type }} · ￥{{ item.price }}/度</div>
            <div class="station-free">空闲 {{ item.freePiles }}/{{ item.totalPiles }} · <span class="dist">{{ item._distanceText }}</span></div>
          </div>
          <el-button size="small" type="primary" @click.stop="goReserve(item.id)">
            预约
          </el-button>
        </div>
      </div>

      <div class="station-list" ref="listRef">
        <div
          v-for="(item, index) in restStations"
          :key="item.id"
          class="station-item"
          :data-id="item.id"
          @click="focusStation($event, item)"
        >
          <div class="station-rank">{{ recommended.length + index + 1 }}</div>
          <div class="station-info">
            <div class="station-name">{{ item.name }}</div>
            <div class="station-type">{{ item.type }} · ￥{{ item.price }}/度</div>
            <div class="station-free">空闲 {{ item.freePiles }}/{{ item.totalPiles }} · <span class="dist">{{ item._distanceText }}</span></div>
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
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../../utils/request'

const router = useRouter()

let map = null
let markers = []
let infoWindow = null
let currentMarker = null   // 当前位置圆点标记
let currentCircle = null   // 当前位置精度光圈

const searchKeyword = ref('')      // 输入框草稿，不直接触发过滤
const activeKeyword = ref('')     // 点搜索/回车后生效的关键词
const stationList = ref([])
const listRef = ref(null)
const myPos = ref(null)   // 定位成功后的当前坐标 {lng, lat}

// 地图默认中心（重庆主城），未定位时用它兜底估算距离
const DEFAULT_POS = { lng: 106.5516, lat: 29.5630 }

// 经纬度直线距离（haversine，单位 km）
const distanceKm = (lng1, lat1, lng2, lat2) => {
  const R = 6371
  const rad = d => d * Math.PI / 180
  const dLat = rad(lat2 - lat1)
  const dLng = rad(lng2 - lng1)
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(rad(lat1)) * Math.cos(rad(lat2)) * Math.sin(dLng / 2) ** 2
  return 2 * R * Math.asin(Math.sqrt(a))
}

// 给每个站点挂上距离并按由近到远排序
const nearStations = computed(() => {
  const pos = myPos.value || DEFAULT_POS
  const arr = stationList.value.map(s => {
    let distance = Infinity
    let distanceText = '距离未知'
    if (s.lng && s.lat) {
      distance = distanceKm(pos.lng, pos.lat, parseFloat(s.lng), parseFloat(s.lat))
      distanceText = distance < 1 ? `${(distance * 1000).toFixed(0)} m` : `${distance.toFixed(1)} km`
    }
    return { ...s, _distance: distance, _distanceText: distanceText }
  })
  return arr.sort((a, b) => a._distance - b._distance)
})

// 关键词过滤：匹配充电站名称或地址；清空关键词时恢复全量
const filteredStations = computed(() => {
  const kw = activeKeyword.value.trim().toLowerCase()
  if (!kw) return nearStations.value
  return nearStations.value.filter(s =>
    (s.name || '').toLowerCase().includes(kw) || (s.address || '').toLowerCase().includes(kw))
})

// 就近推荐：距离最近的前 3 个
const recommended = computed(() => filteredStations.value.slice(0, 3))
// 其余站点（去掉已推荐的，避免重复展示）
const restStations = computed(() => filteredStations.value.filter(s => !recommended.value.some(r => r.id === s.id)))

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
      <div style="font-size:15px;font-weight:600;margin-bottom:6px;color:var(--text)">${station.name}</div>
      <div style="font-size:12px;color:var(--text-muted);margin-bottom:4px">${station.address || ''}</div>
      <div style="font-size:12px;color:var(--text-sub);margin-bottom:6px">${station.type} · 空闲 ${station.freePiles}/${station.totalPiles} 桩</div>
      <div style="font-size:16px;color:#f56c6c;font-weight:600;margin-bottom:8px">￥${station.price}/度</div>
      <button onclick="window.__reserveStation(${station.id})" style="background:#0ea77b;color:#fff;border:none;padding:5px 14px;border-radius:4px;cursor:pointer;font-size:13px">立即预约</button>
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
  if (!map) return
  // 点击搜索/回车：才把草稿关键词应用到列表过滤与定位
  activeKeyword.value = searchKeyword.value.trim()
  if (!activeKeyword.value) return
  const hits = filteredStations.value
  if (hits.length === 0) {
    ElMessage.warning('未找到相关充电站，请换个名称或地址关键词')
    return
  }
  // 定位并高亮第一个命中站点；多个命中时提示数量
  focusStation(null, hits[0])
  if (hits.length > 1) ElMessage.success(`找到 ${hits.length} 个相关充电站，已定位第一个`)
}

// 清空搜索框：恢复全量站点
const onClearSearch = () => {
  activeKeyword.value = ''
}

// 清除上一次的当前位置标记
const clearCurrentMarker = () => {
  if (currentMarker) { try { map.removeOverlay(currentMarker) } catch (e) {} currentMarker = null }
  if (currentCircle) { try { map.removeOverlay(currentCircle) } catch (e) {} currentCircle = null }
}

const locateCurrent = () => {
  if (!map) return
  const geo = new BMap.Geolocation()
  geo.getCurrentPosition(r => {
    if (geo.getStatus() === 0) {
      myPos.value = { lng: r.point.lng, lat: r.point.lat }
      map.centerAndZoom(r.point, 15)
      clearCurrentMarker()

      // 1) 精度光圈（半透明蓝色圆，表示定位大致范围）
      currentCircle = new BMap.Circle(r.point, 120, {
        strokeColor: '#0ea77b',
        strokeWeight: 1,
        strokeOpacity: 0.5,
        fillColor: '#0ea77b',
        fillOpacity: 0.12
      })
      map.addOverlay(currentCircle)

      // 2) 当前位置圆点（蓝色实心 + 白边 + 外圈淡蓝光晕，SVG 图标）
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="34" height="34" viewBox="0 0 34 34">
        <circle cx="17" cy="17" r="15" fill="rgba(14,167,123,0.18)"/>
        <circle cx="17" cy="17" r="8" fill="#0ea77b" stroke="#ffffff" stroke-width="3"/>
      </svg>`
      const iconUrl = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)
      const myIcon = new BMap.Icon(iconUrl, new BMap.Size(34, 34), { anchor: new BMap.Size(17, 17) })
      currentMarker = new BMap.Marker(r.point)
      currentMarker.setIcon(myIcon)
      map.addOverlay(currentMarker)
    } else {
      ElMessage.warning('定位失败，请检查浏览器定位权限后重试')
    }
  }, { enableHighAccuracy: true })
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
  background: #f7f9fc;
}

.panel-sub {
  font-size: 12px;
  color: var(--text-muted);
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
  background: #e8f7f2;
}

.station-rank {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #0ea77b;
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
  color: var(--text-muted);
  margin-bottom: 2px;
}

.station-free {
  font-size: 12px;
  color: #67c23a;
}

.recommend {
  padding: 12px 8px 4px;
  border-bottom: 1px dashed var(--border);
}

.recommend-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  padding: 0 4px 10px;
}

.recommend-sub {
  font-size: 12px;
  color: var(--text-muted);
  font-weight: normal;
  margin-left: 6px;
}

.recommend-item {
  background: #fff7f0;
  border: 1px solid #ffe4d6;
}

.recommend-item:hover {
  background: #fff1e6;
}

.station-rank.hot {
  background: #f56c6c;
}

.dist {
  color: #0ea77b;
  font-weight: 600;
}
</style>
