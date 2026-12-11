<template>
  <div class="station-admin">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div><h2>站点与设备管理</h2><p>共 {{ stations.length }} 个站点，{{ totalPiles }} 个桩位</p></div>
      </div>
      <div class="tools">
        <el-input v-model="keyword" placeholder="搜索站点" clearable style="width: 200px"
          @keyup.enter="load" @clear="load" />
        <el-button @click="load">刷新</el-button>
        <el-button type="primary" @click="openStation()">新增站点</el-button>
      </div>
    </div>

    <el-card class="panel" shadow="never">
      <el-table :data="stations" v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="站点名称" min-width="180" />
        <el-table-column prop="address" label="地址" min-width="220" show-overflow-tooltip />
        <el-table-column prop="type" label="主桩型" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.type === '快充' ? 'danger' : 'success'" effect="plain">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="桩位" width="120">
          <template #default="{ row }">
            <span class="green">{{ row.freePiles }}</span> / {{ row.totalPiles }}
          </template>
        </el-table-column>
        <el-table-column label="单价" width="100">
          <template #default="{ row }">￥{{ row.price }}/度</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 1 ? 'success' : 'info'">
              {{ row.status === 1 ? '运营中' : '已下线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="360">
          <template #default="{ row }">
            <el-button size="small" @click="openPiles(row)">桩位</el-button>
            <el-button size="small" @click="openStation(row)">编辑</el-button>
            <el-button size="small" :type="row.status === 1 ? 'warning' : 'success'" plain
              @click="toggleStation(row)">{{ row.status === 1 ? '下线' : '上线' }}</el-button>
            <el-button size="small" type="danger" plain @click="removeStation(row)">删除</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无站点" /></template>
      </el-table>
    </el-card>

    <!-- 站点编辑 -->
    <el-dialog v-model="stationDialog" :title="stationForm.id ? '编辑站点' : '新增站点'" width="560px">
      <el-form :model="stationForm" label-width="100px">
        <el-form-item label="站点名称"><el-input v-model="stationForm.name" maxlength="30" /></el-form-item>
        <el-form-item label="详细地址"><el-input v-model="stationForm.address" maxlength="60" /></el-form-item>
        <el-form-item label="经度 lng"><el-input-number v-model="stationForm.lng" :precision="4" :step="0.01" controls-position="right" style="width: 200px" /></el-form-item>
        <el-form-item label="纬度 lat"><el-input-number v-model="stationForm.lat" :precision="4" :step="0.01" controls-position="right" style="width: 200px" /></el-form-item>
        <el-form-item label="开放时间">
          <el-input v-model="stationForm.openTime" placeholder="如 08:00-22:00" />
        </el-form-item>

        <!-- 新增站点时才显示批量桩位配置 -->
        <template v-if="!stationForm.id">
          <el-divider content-position="left">批量配置桩位</el-divider>
          <el-form-item label="快充桩数量">
            <el-input-number v-model="stationForm.fastCount" :min="0" :max="50" />
            <span style="margin-left:10px;color:var(--text-muted);font-size:12px">台</span>
          </el-form-item>
          <el-form-item label="快充功率/单价">
            <el-input-number v-model="stationForm.fastPower" :min="10" :max="240" :step="10" :precision="1" style="width:130px" />
            <span style="margin:0 6px;color:var(--text-muted)">kW</span>
            <el-input-number v-model="stationForm.fastPrice" :min="0.1" :max="5" :step="0.1" :precision="2" style="width:110px" />
            <span style="margin-left:6px;color:var(--text-muted)">元/度</span>
          </el-form-item>
          <el-form-item label="慢充桩数量">
            <el-input-number v-model="stationForm.slowCount" :min="0" :max="50" />
            <span style="margin-left:10px;color:var(--text-muted);font-size:12px">台</span>
          </el-form-item>
          <el-form-item label="慢充功率/单价">
            <el-input-number v-model="stationForm.slowPower" :min="3" :max="20" :step="1" :precision="1" style="width:130px" />
            <span style="margin:0 6px;color:var(--text-muted)">kW</span>
            <el-input-number v-model="stationForm.slowPrice" :min="0.1" :max="5" :step="0.1" :precision="2" style="width:110px" />
            <span style="margin-left:6px;color:var(--text-muted)">元/度</span>
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <el-button @click="stationDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveStation">保存</el-button>
      </template>
    </el-dialog>

    <!-- 桩位管理 -->
    <el-dialog v-model="pileDialog" :title="`${current.name} · 桩位管理`" width="720px">
      <div class="pile-tools">
        <el-input v-model="pileForm.deviceNo" placeholder="桩位编号，如 A09" style="width: 150px" />
        <el-select v-model="pileForm.pileType" style="width: 110px">
          <el-option label="快充" value="快充" />
          <el-option label="慢充" value="慢充" />
        </el-select>
        <el-input-number v-model="pileForm.power" :min="1" :max="480" :step="7" style="width: 130px" />
        <el-input-number v-model="pileForm.price" :min="0.1" :max="5" :step="0.1" :precision="2" style="width: 130px" />
        <el-button type="primary" @click="addPile">新增桩位</el-button>
      </div>

      <el-table :data="piles" style="width: 100%; margin-top: 14px" max-height="380">
        <el-table-column prop="deviceNo" label="编号" width="100" />
        <el-table-column prop="pileType" label="类型" width="90" />
        <el-table-column prop="power" label="功率(kW)" width="110" />
        <el-table-column label="单价" width="100">
          <template #default="{ row }">￥{{ row.price }}</template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 0 ? 'success' : row.status === 1 ? 'warning' : row.status === 4 ? 'primary' : 'danger'">
              {{ row.statusText }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="切换状态" min-width="240">
          <template #default="{ row }">
            <el-button size="small" @click="setPileStatus(row, 0)">空闲</el-button>
            <el-button size="small" type="warning" plain @click="setPileStatus(row, 2)">故障</el-button>
            <el-button size="small" type="info" plain @click="setPileStatus(row, 3)">离线</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { adminApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从看板卡片进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'dashboard')
const goBack = () => router.push('/admin/dashboard')

const loading = ref(false)
const saving = ref(false)
const keyword = ref('')
const stations = ref([])
const piles = ref([])
const current = ref({})
const stationDialog = ref(false)
const pileDialog = ref(false)
const stationForm = ref({
  id: null, name: '', address: '', openTime: '24 小时',
  lng: null, lat: null,
  fastCount: 4, slowCount: 2,
  fastPower: 60, slowPower: 7,
  fastPrice: 1.2, slowPrice: 1.0,
})
const pileForm = ref({ deviceNo: '', pileType: '快充', power: 60, price: 1.2 })

const totalPiles = computed(() => stations.value.reduce((n, s) => n + s.totalPiles, 0))

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.stations(keyword.value)
    if (res.code === 200) stations.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const openStation = (row) => {
  if (row) {
    stationForm.value = {
      id: row.id, name: row.name, address: row.address,
      openTime: row.openTime || '24 小时',
      lng: row.lng, lat: row.lat,
      fastCount: 0, slowCount: 0,
      fastPower: 60, slowPower: 7,
      fastPrice: 1.2, slowPrice: 1.0,
    }
  } else {
    stationForm.value = {
      id: null, name: '', address: '', openTime: '24 小时',
      lng: null, lat: null,
      fastCount: 4, slowCount: 2,
      fastPower: 60, slowPower: 7,
      fastPrice: 1.2, slowPrice: 1.0,
    }
  }
  stationDialog.value = true
}

const saveStation = async () => {
  if (!stationForm.value.name || !stationForm.value.address) {
    return ElMessage.error('请填写站点名称和地址')
  }
  saving.value = true
  try {
    const payload = {
      name: stationForm.value.name,
      address: stationForm.value.address,
      openTime: stationForm.value.openTime,
      lng: stationForm.value.lng,
      lat: stationForm.value.lat,
    }
    if (!stationForm.value.id) {
      // 新增时才传批量桩位配置
      payload.fastCount = stationForm.value.fastCount
      payload.slowCount = stationForm.value.slowCount
      payload.fastPower = stationForm.value.fastPower
      payload.slowPower = stationForm.value.slowPower
      payload.fastPrice = stationForm.value.fastPrice
      payload.slowPrice = stationForm.value.slowPrice
    }
    const res = stationForm.value.id
      ? await adminApi.editStation(stationForm.value.id, payload)
      : await adminApi.addStation(payload)
    if (res.code === 200) {
      ElMessage.success('站点保存成功')
      stationDialog.value = false
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    saving.value = false
  }
}

const toggleStation = async (row) => {
  const target = row.status === 1 ? 0 : 1
  const res = await adminApi.setStationStatus(row.id, target)
  if (res.code === 200) {
    ElMessage.success(target === 1 ? '站点已上线' : '站点已下线')
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

const removeStation = (row) => {
  ElMessageBox.confirm(
    `确认删除站点「${row.name}」？该站点下 ${row.totalPiles} 个桩位也会一并删除，此操作不可恢复！`,
    '危险操作',
    { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'error' }
  ).then(async () => {
    const res = await adminApi.deleteStation(row.id)
    if (res.code === 200) {
      ElMessage.success('站点已删除')
      load()
    } else {
      ElMessage.error(res.msg)
    }
  }).catch(() => {})
}

const openPiles = async (row) => {
  current.value = row
  pileForm.value.deviceNo = ''
  const res = await adminApi.piles(row.id)
  if (res.code === 200) piles.value = res.data
  pileDialog.value = true
}

const addPile = async () => {
  if (!pileForm.value.deviceNo) return ElMessage.error('请填写桩位编号')
  const res = await adminApi.addPile({ ...pileForm.value, stationId: current.value.id })
  if (res.code === 200) {
    ElMessage.success('桩位已新增')
    pileForm.value.deviceNo = ''
    openPiles(current.value)
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

const setPileStatus = async (row, status) => {
  const res = await adminApi.setPileStatus(row.id, status)
  if (res.code === 200) {
    ElMessage.success('桩位状态已更新')
    openPiles(current.value)
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(load)
</script>

<style scoped>
.station-admin { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.tools { display: flex; gap: 10px; }
.panel { border-radius: var(--radius-lg); }
.green { color: #67c23a; font-weight: 600; }
.pile-tools { display: flex; gap: 8px; align-items: center; }
</style>
