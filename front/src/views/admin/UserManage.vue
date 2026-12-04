<template>
  <div class="user-manage">
    <div class="page-header">
      <div><h2>用户管理</h2><p>共 {{ total }} 位注册用户</p></div>
      <div class="tools">
        <el-input v-model="phone" placeholder="按手机号搜索" clearable style="width: 200px"
          @keyup.enter="load" @clear="load" />
        <el-select v-model="status" style="width: 130px" @change="load">
          <el-option label="全部状态" value="all" />
          <el-option label="正常" value="1" />
          <el-option label="已禁用" value="0" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
      </div>
    </div>

    <el-card class="panel" shadow="never">
      <el-table :data="list" v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="头像" width="80">
          <template #default="{ row }">
            <el-avatar :size="36" :src="row.avatar">{{ (row.nickname || row.username || 'U').slice(0, 1) }}</el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" width="140" />
        <el-table-column prop="username" label="用户名" width="120">
          <template #default="{ row }">{{ row.username || '-' }}</template>
        </el-table-column>
        <el-table-column prop="nickname" label="昵称" width="120" />
        <el-table-column label="余额" width="110">
          <template #default="{ row }"><span class="money">￥{{ row.balance }}</span></template>
        </el-table-column>
        <el-table-column prop="carbonPoints" label="积分" width="90" />
        <el-table-column prop="createTime" label="注册时间" width="180" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 1 ? 'success' : 'danger'">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="190">
          <template #default="{ row }">
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" :type="row.status === 1 ? 'danger' : 'success'" plain
              @click="toggle(row)">{{ row.status === 1 ? '禁用' : '启用' }}</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="没有匹配的用户" /></template>
      </el-table>

      <el-pagination v-if="total > size" style="margin-top: 16px; justify-content: flex-end"
        layout="total, prev, pager, next" :total="total" :page-size="size"
        v-model:current-page="page" @current-change="load" />
    </el-card>

    <el-dialog v-model="editDialog" title="编辑用户" width="420px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="手机号"><el-input v-model="editForm.phone" disabled /></el-form-item>
        <el-form-item label="昵称"><el-input v-model="editForm.nickname" maxlength="20" /></el-form-item>
        <el-form-item label="余额">
          <el-input-number v-model="editForm.balance" :min="0" :precision="2" :step="10" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const loading = ref(false)
const saving = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const phone = ref('')
const status = ref('all')
const editDialog = ref(false)
const editForm = ref({ id: null, phone: '', nickname: '', balance: 0 })

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.users({ phone: phone.value, status: status.value, page: page.value, size: size.value })
    if (res.code === 200) {
      list.value = res.data.list
      total.value = res.data.total
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}

const openEdit = (row) => {
  editForm.value = { id: row.id, phone: row.phone, nickname: row.nickname, balance: row.balance }
  editDialog.value = true
}

const saveUser = async () => {
  saving.value = true
  try {
    const res = await adminApi.updateUser(editForm.value.id, {
      nickname: editForm.value.nickname,
      balance: editForm.value.balance
    })
    if (res.code === 200) {
      ElMessage.success('用户资料已更新')
      editDialog.value = false
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    saving.value = false
  }
}

const toggle = async (row) => {
  const target = row.status === 1 ? 0 : 1
  const res = await adminApi.setUserStatus(row.id, target)
  if (res.code === 200) {
    ElMessage.success(target === 1 ? '已启用该用户' : '已禁用该用户')
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(load)
</script>

<style scoped>
.user-manage { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.tools { display: flex; gap: 10px; }
.panel { border-radius: var(--radius-lg); }
.money { color: #f56c6c; font-weight: 600; }
</style>
