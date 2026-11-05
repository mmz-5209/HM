<template>
  <div class="order-list">
    <el-page-header @back="$router.back()" content="我的订单" />

    <el-tabs v-model="activeTab" class="order-tabs">
      <el-tab-pane label="全部" name="all" />
      <el-tab-pane label="待核销" name="0" />
      <el-tab-pane label="充电中" name="1" />
      <el-tab-pane label="已完成" name="2" />
      <el-tab-pane label="已取消" name="3" />
    </el-tabs>

    <div class="list-content">
      <el-card
        v-for="order in filteredOrders"
        :key="order.id"
        class="order-card"
        shadow="hover"
        @click="goDetail(order.id)"
      >
        <div class="order-header">
          <span class="station-name">{{ order.stationName }}</span>
          <el-tag :type="statusType[order.status]">{{ statusText[order.status] }}</el-tag>
        </div>
        <div class="order-info">
          <p>桩位编号：{{ order.pileNo }}</p>
          <p>预计到达：{{ order.expectArriveTime }}</p>
          <p class="price">预支付：￥{{ order.prePayAmount.toFixed(2) }}</p>
        </div>
      </el-card>

      <el-empty v-if="filteredOrders.length === 0" description="暂无对应订单" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { mockData } from '../../utils/request'

const router = useRouter()
const activeTab = ref('all')
const orders = ref(mockData.orders)

// 状态文本映射
const statusText = {
  0: '待核销',
  1: '充电中',
  2: '已完成',
  3: '已取消'
}
// 状态标签颜色映射
const statusType = {
  0: 'warning',
  1: 'primary',
  2: 'success',
  3: 'info'
}

// 按tab筛选订单
const filteredOrders = computed(() => {
  if (activeTab.value === 'all') return orders.value
  return orders.value.filter(item => item.status == activeTab.value)
})

// 跳转到订单详情
const goDetail = (id) => {
  router.push(`/order/${id}`)
}
</script>

<style scoped>
.order-list {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}
.order-tabs {
  background: #fff;
  margin-top: 20px;
  border-radius: 8px;
  padding: 0 10px;
}
.list-content {
  margin-top: 15px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.order-card {
  cursor: pointer;
  transition: all 0.2s;
}
.order-card:hover {
  transform: translateY(-2px);
}
.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.station-name {
  font-weight: bold;
  font-size: 16px;
}
.order-info p {
  margin: 5px 0;
  color: #666;
  font-size: 14px;
}
.price {
  color: #f56c6c;
  font-weight: bold;
  margin-top: 8px;
}
</style>
