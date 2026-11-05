<template>
  <div class="station-admin">
    <el-container>
      <!-- 左侧侧边栏 -->
      <el-aside width="200px" class="aside">
        <div class="logo">运营后台</div>
        <el-menu
          default-active="/admin/station"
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
        <!-- 顶部头部 -->
        <el-header class="header">
          <span>站点设备管理</span>
          <el-button type="primary" @click="handleAdd">新增站点</el-button>
        </el-header>

        <!-- 主内容区 -->
        <el-main class="main">
          <el-card>
            <el-table :data="stationList" border stripe style="width: 100%">
              <el-table-column prop="id" label="站点ID" width="80" align="center" />
              <el-table-column prop="name" label="站点名称" />
              <el-table-column prop="address" label="站点地址" />
              <el-table-column prop="type" label="桩型" width="80" align="center" />
              <el-table-column prop="totalPiles" label="总桩数" width="80" align="center" />
              <el-table-column prop="freePiles" label="空闲数" width="80" align="center" />
              <el-table-column prop="price" label="单价(元/度)" width="110" align="center" />
              <el-table-column label="运营状态" width="100" align="center">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                    {{ scope.row.status === 1 ? '运营中' : '已下线' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="220" align="center" fixed="right">
                <template #default="scope">
                  <el-button size="small" type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
                  <el-button size="small" type="warning" link @click="handlePile(scope.row)">桩位管理</el-button>
                  <el-button
                    size="small"
                    :type="scope.row.status === 1 ? 'danger' : 'success'"
                    link
                    @click="toggleStatus(scope.row)"
                  >
                    {{ scope.row.status === 1 ? '下线' : '上线' }}
                  </el-button>
                </template>
              </el-table-column>
            </el-table>

            <!-- 分页 -->
            <el-pagination
              style="margin-top: 20px; justify-content: flex-end; display: flex;"
              :total="stationList.length"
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
import { ElMessage, ElMessageBox } from 'element-plus'
import { mockData } from '../../utils/request'

const stationList = ref(mockData.stations)

// 新增站点
const handleAdd = () => {
  ElMessage.info('新增站点弹窗功能，可扩展表单提交')
}

// 编辑站点
const handleEdit = (row) => {
  ElMessage.info(`编辑站点：${row.name}`)
}

// 桩位管理
const handlePile = (row) => {
  ElMessage.info(`进入站点${row.name}的桩位管理`)
}

// 切换上下线状态
const toggleStatus = (row) => {
  const action = row.status === 1 ? '下线' : '上线'
  ElMessageBox.confirm(`确认${action}站点「${row.name}」？`, '操作确认', {
    type: 'warning',
    confirmButtonText: '确认',
    cancelButtonText: '取消'
  }).then(() => {
    row.status = row.status === 1 ? 0 : 1
    ElMessage.success(`站点已${action}`)
  })
}
</script>

<style scoped>
.aside {
  background: #304156;
  height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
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
  height: 60px;
  padding: 0 20px;
}
.main {
  background: #f0f2f5;
  margin-left: 200px;
  min-height: calc(100vh - 60px);
}
</style>
