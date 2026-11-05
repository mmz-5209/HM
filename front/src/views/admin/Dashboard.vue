<template>
  <div class="dashboard">
    <el-container>
      <el-aside width="200px" class="aside">
        <div class="logo">运营后台</div>
        <el-menu
          :default-active="activeMenu"
          router
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#409eff"
        >
          <el-menu-item index="/admin/dashboard">数据看板</el-menu-item>
          <el-menu-item index="/admin/station">站点设备管理</el-menu-item>
          <el-menu-item index="/admin/order">订单管理</el-menu-item>
          <el-menu-item index="/admin/rule">规则配置</el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="header">
          <span>管理员：admin</span>
          <el-button text @click="logout">退出登录</el-button>
        </el-header>

        <el-main class="main">
          <!-- 指标卡片 -->
          <el-row :gutter="20">
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-num">{{ stats.userTotal }}</div>
                <div class="stat-label">注册用户数</div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-num">{{ stats.pileTotal }}</div>
                <div class="stat-label">在线桩位数</div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-num">{{ stats.todayOrder }}</div>
                <div class="stat-label">今日订单量</div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-num">￥{{ stats.todayRevenue }}</div>
                <div class="stat-label">今日营收</div>
              </el-card>
            </el-col>
          </el-row>

          <!-- 图表区 -->
          <el-row :gutter="20" style="margin-top: 20px;">
            <el-col :span="12">
              <el-card title="24小时订单趋势">
                <div ref="chart1" style="height: 300px;"></div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card title="站点负荷占比">
                <div ref="chart2" style="height: 300px;"></div>
              </el-card>
            </el-col>
          </el-row>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import * as echarts from 'echarts'

const router = useRouter()
const route = useRoute()
const activeMenu = ref(route.path)
const chart1 = ref(null)
const chart2 = ref(null)

const stats = ref({
  userTotal: 1286,
  pileTotal: 30,
  todayOrder: 156,
  todayRevenue: 8920.50
})

const initCharts = () => {
  // 订单趋势图
  const chartLine = echarts.init(chart1.value)
  chartLine.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: ['00:00','04:00','08:00','12:00','16:00','20:00','24:00']
    },
    yAxis: { type: 'value' },
    series: [{
      data: [5, 3, 20, 35, 42, 38, 13],
      type: 'line',
      smooth: true,
      areaStyle: { color: '#409eff20' },
      lineStyle: { color: '#409eff' }
    }]
  })

  // 站点负荷饼图
  const chartPie = echarts.init(chart2.value)
  chartPie.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: [
        { value: 65, name: '中央公园站' },
        { value: 45, name: '三峡广场站' },
        { value: 80, name: '观音桥站' }
      ]
    }]
  })
}

const logout = () => {
  localStorage.removeItem('adminToken')
  router.push('/admin/login')
}

onMounted(() => {
  initCharts()
})
</script>

<style scoped>
.aside {
  background: #304156;
  height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
}
.logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  background: #2b2f3a;
}
.header {
  background: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #ebeef5;
  margin-left: 200px;
}
.main {
  background: #f0f2f5;
  margin-left: 200px;
}
.stat-card { text-align: center; }
.stat-num {
  font-size: 28px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 8px;
}
.stat-label { color: #909399; }
</style>
