<template>
  <div class="record-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>预约与记录</h2>
          <p>共 {{ filteredOrders.length }} 条记录，可在此核销、结束充电或取消预约</p>
        </div>
      </div>
      <div class="header-tools">
        <el-button @click="load">刷新</el-button>
        <el-button type="primary" @click="openReserve">新建预约</el-button>
      </div>
    </div>

    <el-row :gutter="18" class="summary">
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">充电次数</div><div class="sum-val">{{ doneOrders.length }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">累计花费</div><div class="sum-val red">￥{{ totalCost }}</div></div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card"><div class="sum-label">获得积分</div><div class="sum-val green">{{ totalPoints }}</div></div>
      </el-col>
    </el-row>

    <el-card class="panel" shadow="never">
      <el-tabs v-model="activeOrderTab" @tab-change="handleTab">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane label="待核销" name="0" />
        <el-tab-pane label="充电中" name="1" />
        <el-tab-pane label="已完成" name="2" />
        <el-tab-pane label="已取消" name="3" />
      </el-tabs>

      <el-table :data="filteredOrders" v-loading="loading" style="width: 100%" :row-style="{ height: '64px' }">
        <el-table-column prop="orderNo" label="订单号" width="180" />
        <el-table-column prop="stationName" label="充电站" min-width="180" />
        <el-table-column prop="pileNo" label="桩位" width="100" />
        <el-table-column prop="expectArriveTime" label="预约到达" width="170" />
        <el-table-column prop="durationHours" label="时长" width="90">
          <template #default="{ row }">{{ row.durationHours }} 小时</template>
        </el-table-column>
        <el-table-column prop="prePayAmount" label="预付金额" width="110">
          <template #default="{ row }">￥{{ row.prePayAmount }}</template>
        </el-table-column>
        <el-table-column prop="statusText" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ row.statusText }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/order/${row.id}`)">详情</el-button>
            <el-button v-if="row.status === 0" type="primary" size="small"
              @click="$router.push(`/order/${row.id}`)">核销</el-button>
            <el-button v-if="row.status === 0" type="danger" size="small" plain
              @click="cancelOrder(row)">取消</el-button>
            <el-button v-if="row.status === 1" type="warning" size="small"
              @click="stopOrder(row)">结束充电</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无订单" /></template>
      </el-table>
    </el-card>

    <!-- 预约充电弹窗 -->
    <el-dialog v-model="reserveDialog" title="预约充电" width="760px" :close-on-click-modal="false">
      <el-row :gutter="18">
        <el-col :xs="24" :lg="15">
          <el-form label-width="90px" label-position="left">
            <el-form-item label="选择站点">
              <el-select v-model="form.stationId" placeholder="请选择充电站" style="width: 100%" @change="onStationChange">
                <el-option v-for="s in stationList" :key="s.id"
                  :label="`${s.name} · 空闲 ${s.freePiles}/${s.totalPiles}`" :value="s.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="到达时间">
              <el-date-picker v-model="form.expectArrive" type="datetime"
                placeholder="选择到站时间" format="YYYY-MM-DD HH:mm"
                value-format="YYYY-MM-DDTHH:mm:ss" :disabled-date="disabledDate" style="width: 100%" />
            </el-form-item>
            <el-form-item label="充电时长">
              <el-radio-group v-model="form.durationHours">
                <el-radio-button :value="1">1 小时</el-radio-button>
                <el-radio-button :value="2">2 小时</el-radio-button>
                <el-radio-button :value="3">3 小时</el-radio-button>
                <el-radio-button :value="4">4 小时</el-radio-button>
              </el-radio-group>
            </el-form-item>
            <el-form-item label="桩型">
              <el-radio-group v-model="form.portType" @change="onPortTypeChange">
                <el-radio-button value="快充">快充（约 60kW）</el-radio-button>
                <el-radio-button value="慢充">慢充（约 7kW）</el-radio-button>
              </el-radio-group>
            </el-form-item>
            <el-form-item label="指定桩位">
              <el-select v-model="form.pileId" placeholder="不选则系统自动分配空闲桩" clearable style="width: 100%">
                <el-option v-for="p in availablePiles" :key="p.id"
                  :label="`${p.deviceNo} · ${p.pileType} · ${p.power}kW · ￥${p.price}/度 · ${p.statusText}`"
                  :value="p.id" :disabled="p.status !== 0" />
              </el-select>
            </el-form-item>
          </el-form>
        </el-col>
        <el-col :xs="24" :lg="9">
          <el-card class="fee-card" shadow="never">
            <template #header><span class="fee-title">费用预结算</span></template>
            <div class="fee-row"><span>站点单价</span><b>￥{{ currentStation.price || '-' }}/度</b></div>
            <div class="fee-row"><span>桩位功率</span><b>{{ estimatePower }} kW</b></div>
            <div class="fee-row"><span>预约时长</span><b>{{ form.durationHours }} 小时</b></div>
            <div class="fee-row"><span>预计电量</span><b>{{ estimateKwh }} 度</b></div>
            <el-divider />
            <div class="fee-total"><span>预付金额</span><b>￥{{ estimateFee }}</b></div>
            <div class="fee-balance">当前余额：￥{{ user.balance ?? 0 }}</div>
            <el-button type="primary" size="large" style="width: 100%; margin-top: 12px"
              :loading="submitting" @click="submitReserve">确认预约并支付</el-button>
          </el-card>
        </el-col>
      </el-row>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { orderApi, stationApi, userApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const orders = ref([])
const activeOrderTab = ref('all')

const filteredOrders = computed(() => {
  if (activeOrderTab.value === 'all') return orders.value
  return orders.value.filter(o => String(o.status) === activeOrderTab.value)
})

const doneOrders = computed(() => orders.value.filter(o => o.status === 2))
const totalCost = computed(() =>
  doneOrders.value.reduce((n, r) => n + Number(r.actualChargeFee || 0), 0).toFixed(2))
const totalPoints = computed(() => doneOrders.value.length * 10)

const statusType = (s) => (['warning', 'success', 'info', 'danger'][s] || 'info')

const load = async () => {
  loading.value = true
  try {
    const res = await orderApi.list('all')
    if (res.code === 200) orders.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const handleTab = () => {}

// ===== 预约充电弹窗 =====
const reserveDialog = ref(false)
const submitting = ref(false)
const stationList = ref([])
const piles = ref([])
const user = ref({})
const form = ref({ stationId: null, expectArrive: '', durationHours: 1, portType: '快充', pileId: null })

const currentStation = computed(() => stationList.value.find(s => s.id === form.value.stationId) || {})
const availablePiles = computed(() => piles.value.filter(p => p.pileType === form.value.portType))
const pickedPile = computed(() => piles.value.find(p => p.id === form.value.pileId))
const estimatePower = computed(() => pickedPile.value ? pickedPile.value.power : (form.value.portType === '快充' ? 60 : 7))
const estimateKwh = computed(() => (estimatePower.value * form.value.durationHours).toFixed(1))
const estimateFee = computed(() => (estimatePower.value * form.value.durationHours * (currentStation.value.price || 0)).toFixed(2))

const disabledDate = (d) => d.getTime() < Date.now() - 86400000

const pad = (n) => String(n).padStart(2, '0')
const defaultArriveTime = () => {
  const t = new Date(Date.now() + 30 * 60000)
  return `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}T${pad(t.getHours())}:${pad(t.getMinutes())}:00`
}

const openReserve = async () => {
  form.value = { stationId: null, expectArrive: defaultArriveTime(), durationHours: 1, portType: '快充', pileId: null }
  piles.value = []
  reserveDialog.value = true
  try {
    const [sRes, uRes] = await Promise.all([stationApi.list(''), userApi.info()])
    if (sRes.code === 200) stationList.value = sRes.data
    if (uRes.code === 200) user.value = uRes.data
  } catch (e) { /* 忽略加载异常 */ }
}

const onStationChange = async (id) => {
  form.value.pileId = null
  if (!id) { piles.value = []; return }
  const res = await stationApi.detail(id)
  if (res.code === 200) {
    piles.value = res.data.piles || []
    form.value.portType = res.data.type || '快充'
  }
}

const onPortTypeChange = () => { form.value.pileId = null }

const submitReserve = async () => {
  if (!form.value.stationId) return ElMessage.error('请选择预约站点')
  if (!form.value.expectArrive) return ElMessage.error('请选择到达时间')
  if (Number(user.value.balance || 0) < Number(estimateFee.value)) return ElMessage.error('账户余额不足，请先充值')
  submitting.value = true
  try {
    const res = await orderApi.create({
      stationId: Number(form.value.stationId),
      expectArrive: form.value.expectArrive,
      durationHours: form.value.durationHours,
      portType: form.value.portType,
      pileId: form.value.pileId
    })
    if (res.code === 200) {
      ElMessage.success(`预约成功，桩位 ${res.data.pileNo}，充电密码 ${res.data.password}`)
      reserveDialog.value = false
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    submitting.value = false
  }
}

const cancelOrder = async (row) => {
  try {
    await ElMessageBox.confirm(
      `取消后预付款将原路退回账户余额，确认取消订单 ${row.orderNo}？`,
      '取消预约',
      { type: 'warning', confirmButtonText: '确认取消' }
    )
  } catch { return }
  const res = await orderApi.cancel(row.id)
  if (res.code === 200) {
    ElMessage.success(`已取消，退款 ￥${res.data.refundAmount}`)
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

const stopOrder = async (row) => {
  try {
    await ElMessageBox.confirm('结束充电后将按实际充电时长结算，多付部分自动退回余额。', '结束充电',
      { type: 'warning', confirmButtonText: '结束并结算' })
  } catch { return }
  const res = await orderApi.stop(row.id)
  if (res.code === 200) {
    ElMessage.success(`结算完成，实付 ￥${res.data.actualChargeFee}，退款 ￥${res.data.refundAmount}`)
    load()
  } else {
    ElMessage.error(res.msg)
  }
}

onMounted(load)
</script>

<style scoped>
.record-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.header-tools { display: flex; gap: 10px; }
.summary { margin-bottom: 4px; }
.sum-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 18px 22px; margin-bottom: 18px; box-shadow: var(--shadow-soft); }
.sum-label { font-size: 13px; color: var(--text-muted); }
.sum-val { font-size: 26px; font-weight: 700; color: var(--text); margin-top: 6px; }
.sum-val.red { color: #f56c6c; }
.sum-val.green { color: #67c23a; }
.panel { border-radius: var(--radius-lg); }
:deep(.el-table th) { background: #f7f9fc; font-weight: 600; }

/* 预约弹窗费用卡片 */
.fee-card { border: 1px solid var(--border); }
.fee-title { font-size: 15px; font-weight: 600; color: var(--text); }
.fee-row { display: flex; justify-content: space-between; padding: 9px 0; font-size: 14px; color: var(--text-sub); }
.fee-row b { color: var(--text); font-weight: 600; }
.fee-total { display: flex; justify-content: space-between; align-items: center; font-size: 16px; }
.fee-total b { font-size: 24px; color: #f56c6c; }
.fee-balance { font-size: 13px; color: var(--text-sub); margin-top: 10px; }
</style>
