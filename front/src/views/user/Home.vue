<template>
  <div class="home-page">
    <!-- 顶部导航 -->
    <el-header class="header">
      <span class="logo">🔋 充电桩预约系统</span>
      <div class="nav-right">
        <el-button text @click="$router.push('/orders')">我的订单</el-button>
        <el-button text @click="$router.push('/profile')">个人中心</el-button>
      </div>
    </el-header>

    <el-main class="main">
      <!-- 筛选区 -->
      <el-card class="filter-card">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-select v-model="filter.type" placeholder="桩型筛选" clearable style="width: 100%">
              <el-option label="快充" value="快充" />
              <el-option label="慢充" value="慢充" />
            </el-select>
          </el-col>
          <el-col :span="6">
            <el-select v-model="filter.sort" placeholder="排序方式" style="width: 100%">
              <el-option label="价格从低到高" value="price" />
              <el-option label="空闲优先" value="free" />
            </el-select>
          </el-col>
        </el-row>
      </el-card>

      <!-- 站点列表 -->
      <div class="station-list">
        <el-card v-for="station in stationList" :key="station.id" class="station-card" shadow="hover">
          <div class="station-header">
            <span class="station-name">{{ station.name }}</span>
            <el-tag :type="station.freePiles > 0 ? 'success' : 'danger'">
              {{ station.freePiles > 0 ? '空闲' + station.freePiles + '个' : '已满' }}
            </el-tag>
          </div>
          <div class="station-info">
            <p>📍 {{ station.address }}</p>
            <p>⚡ {{ station.type }} · {{ station.price }}元/度 · 共{{ station.totalPiles }}个桩</p>
          </div>
          <div class="station-footer">
            <span class="price">￥{{ station.price }}/度</span>
            <el-button type="primary" :disabled="station.freePiles === 0" @click="goReserve(station.id)">
              立即预约
            </el-button>
          </div>
        </el-card>
      </div>
    </el-main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { mockData } from '../../utils/request'

const router = useRouter()
const filter = ref({ type: '', sort: 'free' })
const stations = ref(mockData.stations)

const stationList = computed(() => {
  let list = [...stations.value]
  // 类型筛选
  if (filter.value.type) {
    list = list.filter(item => item.type === filter.value.type)
  }
  // 排序
  if (filter.value.sort === 'price') {
    list.sort((a, b) => a.price - b.price)
  } else {
    list.sort((a, b) => b.freePiles - a.freePiles)
  }
  return list
})

const goReserve = (id) => {
  router.push(`/reserve/${id}`)
}
</script>

<style scoped>
.header {
  background: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.logo { font-size: 20px; font-weight: bold; color: #409eff; }
.main { background: #f5f7fa; min-height: calc(100vh - 60px); }
.filter-card { margin-bottom: 20px; }
.station-list { display: flex; flex-direction: column; gap: 15px; }
.station-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.station-name { font-size: 18px; font-weight: bold; }
.station-info p { margin: 5px 0; color: #666; }
.station-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 15px;
}
.price { font-size: 20px; color: #f56c6c; font-weight: bold; }
</style>
