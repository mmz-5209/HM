<template>
  <div class="reserve-page" v-loading="loading">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>预约充电</h2>
          <p>{{ station.name }} · {{ station.address }}</p>
        </div>
      </div>
      <el-button @click="$router.push('/station')">换个站点</el-button>
    </div>

    <el-row :gutter="18">
      <el-col :xs="24" :lg="15">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">选择预约时段</span></template>

          <el-form label-width="110px" label-position="left">
            <el-form-item label="预约到达时间">
              <el-date-picker v-model="form.expectArrive" type="datetime"
                placeholder="选择到站时间" format="YYYY-MM-DD HH:mm"
                value-format="YYYY-MM-DDTHH:mm:ss" :disabled-date="disabledDate"
                style="width: 100%" />
            </el-form-item>

            <el-form-item label="预计充电时长">
              <el-radio-group v-model="form.durationHours">
                <el-radio-button :value="1">1 小时</el-radio-button>
                <el-radio-button :value="2">2 小时</el-radio-button>
                <el-radio-button :value="3">3 小时</el-radio-button>
                <el-radio-button :value="4">4 小时</el-radio-button>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="桩型">
              <el-radio-group v-model="form.portType">
                <el-radio-button value="快充">快充（约 60kW）</el-radio-button>
                <el-radio-button value="慢充">慢充（约 7kW）</el-radio-button>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="指定桩位">
              <el-select v-model="form.pileId" placeholder="不选则由系统自动分配空闲桩" clearable style="width: 100%">
                <el-option v-for="p in availablePiles" :key="p.id"
                  :label="`${p.deviceNo} · ${p.pileType} · ${p.power}kW · ￥${p.price}/度`"
                  :value="p.id" :disabled="p.status !== 0" />
              </el-select>
            </el-form-item>
          </el-form>

          <el-divider />

          <div class="pile-grid">
            <div v-for="p in piles" :key="p.id" class="pile-chip"
              :class="{ busy: p.status === 1, reserved: p.status === 4,
                fault: p.status === 2 || p.status === 3, active: form.pileId === p.id }"
              @click="pickPile(p)">
              <div class="chip-no">{{ p.deviceNo }}</div>
              <div class="chip-status">{{ p.statusText }}</div>
            </div>
          </div>
          <div class="pile-legend">蓝色「已预约」表示已被其他用户预约，暂不可选；状态会每 15 秒自动刷新。</div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="9">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">费用预结算</span></template>
          <div class="fee-row"><span>站点单价</span><b>￥{{ station.price }}/度</b></div>
          <div class="fee-row"><span>桩位功率</span><b>{{ estimatePower }} kW</b></div>
          <div class="fee-row"><span>预约时长</span><b>{{ form.durationHours }} 小时</b></div>
          <div class="fee-row"><span>预计电量</span><b>{{ estimateKwh }} 度</b></div>
          <el-divider />
          <div class="fee-total"><span>预付金额</span><b>￥{{ estimateFee }}</b></div>
          <div class="tip">预付款从账户余额扣除，充电结束后按实际时长结算，多付自动退回。</div>
          <div class="balance-line">
            当前余额：<b>￥{{ user.balance ?? 0 }}</b>
            <el-link type="primary" :underline="false" @click="$router.push('/profile')">去充值</el-link>
          </div>
          <el-button type="primary" size="large" style="width: 100%; margin-top: 14px"
            :loading="submitting" @click="submit">确认预约并支付</el-button>
        </el-card>

        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">站点信息</span></template>
          <div class="fee-row"><span>充电站</span><b>{{ station.name }}</b></div>
          <div class="fee-row"><span>地址</span><b class="small">{{ station.address }}</b></div>
          <div class="fee-row"><span>开放时间</span><b>{{ station.openTime || '24 小时' }}</b></div>
          <div class="fee-row"><span>空闲桩</span><b>{{ station.freePiles }}/{{ station.totalPiles }}</b></div>
          <div class="fee-row" v-if="station.reservedPiles"><span>已预约</span><b>{{ station.reservedPiles }}</b></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { stationApi, userApi, orderApi } from '../../api'

const route = useRoute()
const router = useRouter()
// 仅从首页/站点列表（带来源标记）进入时显示返回按钮；侧边栏直接进入不显示
const showBack = computed(() => ['home', 'station', 'orders'].includes(route.query.from))
const goBack = () => {
  if (route.query.from === 'orders') return router.push('/record')
  if (window.history.length > 1) router.back()
  else router.push('/station')
}
const loading = ref(false)
const submitting = ref(false)
const station = ref({})
const piles = ref([])
const user = ref({})

const form = ref({
  expectArrive: '',
  durationHours: 1,
  portType: '快充',
  pileId: null
})

const availablePiles = computed(() => piles.value.filter(p => p.pileType === form.value.portType))
const pickedPile = computed(() => piles.value.find(p => p.id === form.value.pileId))
// 与后端一致：预付款 = 功率(kW) × 时长(h) × 单价(元/度)
const estimatePower = computed(() => {
  if (pickedPile.value) return pickedPile.value.power
  return form.value.portType === '快充' ? 60 : 7
})
const estimateKwh = computed(() => (estimatePower.value * form.value.durationHours).toFixed(1))
const estimateFee = computed(() =>
  (estimatePower.value * form.value.durationHours * (station.value.price || 0)).toFixed(2))

const disabledDate = (d) => d.getTime() < Date.now() - 86400000

// 其他用户下单后，当前页面的桩位状态也要跟着变
let refreshTimer
const refreshPiles = async () => {
  const res = await stationApi.detail(route.params.stationId)
  if (res.code !== 200) return
  station.value = res.data
  piles.value = res.data.piles || []
  if (form.value.pileId) {
    const picked = piles.value.find(p => p.id === form.value.pileId)
    if (!picked || picked.status !== 0) {
      form.value.pileId = null
      ElMessage.warning('你选择的桩位刚刚被其他用户预约，已取消选择，请重新选择')
    }
  }
}

const pickPile = (p) => {
  if (p.status !== 0) {
    ElMessage.warning(`${p.deviceNo} 当前${p.statusText}，不可预约`)
    return
  }
  form.value.pileId = p.id
  form.value.portType = p.pileType
}

const loadData = async () => {
  loading.value = true
  try {
    const [sRes, uRes] = await Promise.all([
      stationApi.detail(route.params.stationId),
      userApi.info()
    ])
    if (sRes.code === 200) {
      station.value = sRes.data
      piles.value = sRes.data.piles || []
      form.value.portType = sRes.data.type || '快充'
    }
    if (uRes.code === 200) user.value = uRes.data
    // 从 AI 推荐带入的预计充电时长
    if (route.query.hours) {
      const h = Number(route.query.hours)
      if (h >= 1 && h <= 6) form.value.durationHours = h
    }
    // 默认 30 分钟后到站
    const t = new Date(Date.now() + 30 * 60000)
    const pad = (n) => String(n).padStart(2, '0')
    form.value.expectArrive = `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}T${pad(t.getHours())}:${pad(t.getMinutes())}:00`
  } finally {
    loading.value = false
  }
}

const submit = async () => {
  if (!form.value.expectArrive) return ElMessage.error('请选择预约到达时间')
  if (Number(user.value.balance || 0) < Number(estimateFee.value)) {
    return ElMessage.error('账户余额不足，请先充值')
  }
  submitting.value = true
  try {
    const res = await orderApi.create({
      stationId: Number(route.params.stationId),
      expectArrive: form.value.expectArrive,
      durationHours: form.value.durationHours,
      portType: form.value.portType,
      pileId: form.value.pileId
    })
    if (res.code === 200) {
      ElMessage.success(`预约成功，桩位 ${res.data.pileNo}，充电密码 ${res.data.password}`)
      router.push(`/order/${res.data.id}`)
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadData()
  refreshTimer = setInterval(refreshPiles, 15000)
})
onUnmounted(() => clearInterval(refreshTimer))
</script>

<style scoped>
.reserve-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }

.pile-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(90px, 1fr)); gap: 10px; }
.pile-chip {
  border: 1px solid var(--border-strong); border-radius: 8px; padding: 10px; text-align: center;
  cursor: pointer; transition: all 0.2s; background: #fff;
}
.pile-chip:hover { border-color: #0ea77b; }
.pile-chip.active { border-color: #0ea77b; background: #e8f7f2; }
.pile-chip.busy { background: #fdf6ec; border-color: #f5dab1; cursor: not-allowed; }
.pile-chip.reserved { background: #ecf5ff; border-color: #b6d8fb; color: #409eff; cursor: not-allowed; }
.pile-chip.reserved .chip-no, .pile-chip.reserved .chip-status { color: #409eff; }
.pile-chip.fault { background: #fef0f0; border-color: #fbc4c4; cursor: not-allowed; }
.pile-legend { font-size: 12px; color: var(--text-muted); margin-top: 10px; line-height: 1.6; }
.chip-no { font-size: 14px; font-weight: 600; color: var(--text); }
.chip-status { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

.fee-row { display: flex; justify-content: space-between; padding: 9px 0; font-size: 14px; color: var(--text-sub); }
.fee-row b { color: var(--text); font-weight: 600; }
.fee-row .small { font-weight: 400; max-width: 60%; text-align: right; }
.fee-total { display: flex; justify-content: space-between; align-items: center; font-size: 16px; }
.fee-total b { font-size: 26px; color: #f56c6c; }
.tip { font-size: 12px; color: var(--text-muted); line-height: 1.6; margin-top: 10px; }
.balance-line { font-size: 13px; color: var(--text-sub); margin-top: 10px; display: flex; gap: 10px; align-items: center; }
</style>
