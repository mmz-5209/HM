<template>
  <div class="order-admin">
    <!-- 复用侧边栏，同上，省略重复代码 -->
    <el-container>
      <el-aside width="200px" class="aside">
        <!-- 同Dashboard的侧边栏 -->
        <div class="logo">运营后台</div>
        <el-menu default-active="/admin/order" router background-color="#304156" text-color="#bfcbd9" active-text-color="#409eff">
          <el-menu-item index="/admin/dashboard">数据看板</el-menu-item>
          <el-menu-item index="/admin/station">站点设备管理</el-menu-item>
          <el-menu-item index="/admin/order">订单管理</el-menu-item>
          <el-menu-item index="/admin/rule">规则配置</el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="header">
          <span>订单管理</span>
        </el-header>
        <el-main class="main">
          <!-- 筛选区 -->
          <el-card class="filter-card">
            <el-row :gutter="20">
              <el-col :span="6">
                <el-input v-model="search.orderNo" placeholder="订单号" clearable />
              </el-col>
              <el-col :span="6">
                <el-select v-model="search.status" placeholder="订单状态" clearable style="width: 100%">
                  <el-option label="待核销" :value="0" />
                  <el-option label="充电中" :value="1" />
                  <el-option label="已完成" :value="2" />
                  <el-option label="已取消" :value="3" />
                </el-select>
              </el-col>
              <el-col :span="6">
                <el-button type="primary">查询</el-button>
                <el-button>重置</el-button>
              </el-col>
            </el-row>
          </el-card>

          <!-- 订单表格 -->
          <el-card style="margin-top: 20px;">
            <el-table :data="orderList" border stripe>
              <el-table-column prop="id" label="订单号" width="180" />
              <el-table-column prop="stationName" label="站点名称" />
              <el-table-column prop="pileNo" label="桩位" width="80" />
              <el-table-column prop="password" label="预约密码" width="100" />
              <el-table-column prop="expectArriveTime" label="预计到达" width="160" />
              <el-table-column prop="prePayAmount" label="预支付" width="100">
                <template #default="scope">￥{{ scope.row.prePayAmount }}</template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="statusType[scope.row.status]">
                    {{ statusText[scope.row.status] }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="200" fixed="right">
                <template #default="scope">
                  <el-button size="small" type="primary" link>详情</el-button>
                  <el-button size="small" type="warning" link>手动核销</el-button>
                  <el-button size="small" type="danger" link>取消订单</el-button>
                </template>
              </el-table-column>
            </el-table>

            <el-pagination
              style="margin-top: 20px; text-align: right;"
              :total="orderList.length"
              :page-size="10"
              layout="total, prev, pager, next"
            />
          </el-card>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { mockData } from '../../utils/request'

const search = ref({ orderNo: '', status: '' })
const orderList = ref(mockData.orders)
const statusText = { 0: '待核销', 1: '充电中', 2: '已完成', 3: '已取消' }
const statusType = { 0: 'warning', 1: 'primary', 2: 'success', 3: 'info' }
</script>

<style scoped>
/* 同Dashboard的布局样式 */
.aside { background: #304156; height: 100vh; position: fixed; left: 0; top: 0; }
.logo { height: 60px; line-height: 60px; text-align: center; color: #fff; font-size: 18px; font-weight: bold; background: #2b2f3a; }
.header { background: #fff; display: flex; align-items: center; border-bottom: 1px solid #ebeef5; margin-left: 200px; }
.main { background: #f0f2f5; margin-left: 200px; }
</style>
