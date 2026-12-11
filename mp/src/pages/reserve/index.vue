<template>
  <view class="page-pad">
    <!-- 站点信息 -->
    <view class="card">
      <view class="station-name">{{ station.name || '选择站点' }}</view>
      <view class="station-addr">{{ station.address }}</view>
      <view class="station-meta">开放 {{ station.openTime || '24 小时' }} · 空闲 {{ station.freePiles }}/{{ station.totalPiles }} 桩<text v-if="station.reservedPiles" class="reserved-text"> · 已预约 {{ station.reservedPiles }}</text> · ￥{{ station.price }}/度</view>
    </view>

    <!-- 预约时段 -->
    <view class="card">
      <view class="card-title">选择预约时段</view>

      <view class="field">
        <view class="label">到达日期</view>
        <picker mode="date" :value="form.arriveDate" :start="today" @change="onDate">
          <view class="input">{{ form.arriveDate || '请选择日期' }}</view>
        </picker>
      </view>
      <view class="field">
        <view class="label">到达时间</view>
        <picker mode="time" :value="form.arriveTime" @change="onTime">
          <view class="input">{{ form.arriveTime || '请选择时间' }}</view>
        </picker>
      </view>

      <view class="label">充电时长</view>
      <view class="chip-row">
        <view v-for="h in [1, 2, 3, 4]" :key="h" class="chip" :class="{ active: form.durationHours === h }"
          @click="form.durationHours = h">{{ h }} 小时</view>
      </view>

      <view class="label">桩型</view>
      <view class="chip-row">
        <view v-for="t in ['快充', '慢充']" :key="t" class="chip" :class="{ active: form.portType === t }"
          @click="form.portType = t">{{ t }}</view>
      </view>

      <view class="label" style="margin-top:24rpx">指定桩位（可选）</view>
      <view class="pile-grid">
        <view v-for="p in piles" :key="p.id" class="pile-chip"
          :class="{ busy: p.status === 1, reserved: p.status === 4,
            fault: p.status === 2 || p.status === 3, active: form.pileId === p.id }"
          @click="pickPile(p)">
          <view class="chip-no">{{ p.deviceNo }}</view>
          <view class="chip-status">{{ p.statusText }}</view>
        </view>
      </view>
      <view class="pile-tip">蓝色「已预约」= 已被其他用户预约，暂不可选；状态自动刷新。</view>
    </view>

    <!-- 费用预结算 -->
    <view class="card">
      <view class="card-title">费用预结算</view>
      <view class="fee-row"><text>站点单价</text><text class="v-bold">￥{{ station.price }}/度</text></view>
      <view class="fee-row"><text>桩位功率</text><text class="v-bold">{{ estimatePower }} kW</text></view>
      <view class="fee-row"><text>预约时长</text><text class="v-bold">{{ form.durationHours }} 小时</text></view>
      <view class="fee-row"><text>预计电量</text><text class="v-bold">{{ estimateKwh }} 度</text></view>
      <view class="fee-total"><text>预付金额</text><text class="v-bold">￥{{ estimateFee }}</text></view>
      <view class="tip">预付款从账户余额扣除，充电结束后按实际时长结算，多付自动退回。</view>
      <view class="balance-line">当前余额：<text class="v-bold">￥{{ Number(user.balance || 0).toFixed(2) }}</text></view>
      <button class="btn-primary" :loading="submitting" @click="submit">确认预约并支付</button>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onLoad, onShow, onHide } from '@dcloudio/uni-app'
import { stationApi, userApi, orderApi } from '../../api'

const stationId = ref(null)
const loaded = ref(false)
const station = ref({})
const piles = ref([])
const user = ref({})
const submitting = ref(false)

const form = ref({ arriveDate: '', arriveTime: '', durationHours: 1, portType: '快充', pileId: null })
const today = new Date().toISOString().slice(0, 10)

const pickedPile = computed(() => piles.value.find(p => p.id === form.value.pileId))
const estimatePower = computed(() => pickedPile.value ? pickedPile.value.power : (form.value.portType === '快充' ? 60 : 7))
const estimateKwh = computed(() => (estimatePower.value * form.value.durationHours).toFixed(1))
const estimateFee = computed(() => (estimatePower.value * form.value.durationHours * (station.value.price || 0)).toFixed(2))

const onDate = (e) => (form.value.arriveDate = e.detail.value)
const onTime = (e) => (form.value.arriveTime = e.detail.value)

const pickPile = (p) => {
  if (p.status !== 0) return uni.showToast({ title: `${p.deviceNo} 当前${p.statusText}，不可预约`, icon: 'none' })
  form.value.pileId = p.id
  form.value.portType = p.pileType
}

// 回到本页或停留时自动刷新，其他用户的预约会立即体现为“已预约”
let refreshTimer = null
const refreshPiles = async () => {
  if (!stationId.value) return
  try {
    const res = await stationApi.detail(stationId.value)
    if (res.code !== 200) return
    station.value = res.data
    piles.value = res.data.piles || []
    if (form.value.pileId) {
      const picked = piles.value.find(p => p.id === form.value.pileId)
      if (!picked || picked.status !== 0) {
        form.value.pileId = null
        uni.showToast({ title: '所选桩位刚刚被预约，请重新选择', icon: 'none' })
      }
    }
  } catch (e) { /* 静默 */ }
}

const startRefresh = () => {
  stopRefresh()
  refreshTimer = setInterval(refreshPiles, 15000)
}
const stopRefresh = () => {
  if (refreshTimer) clearInterval(refreshTimer)
  refreshTimer = null
}

const loadData = async () => {
  try {
    const sRes = await stationApi.detail(stationId.value)
    if (sRes.code === 200) {
      station.value = sRes.data
      piles.value = sRes.data.piles || []
      form.value.portType = sRes.data.type || '快充'
    }
  } catch (e) { /* 静默 */ }
  try {
    const uRes = await userApi.info()
    if (uRes.code === 200) user.value = uRes.data
  } catch (e) { /* 未登录 */ }
  const t = new Date(Date.now() + 30 * 60000)
  const pad = (n) => String(n).padStart(2, '0')
  form.value.arriveDate = `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}`
  form.value.arriveTime = `${pad(t.getHours())}:${pad(t.getMinutes())}`
  loaded.value = true
}

const submit = async () => {
  if (!form.value.arriveDate || !form.value.arriveTime) return uni.showToast({ title: '请选择预约到达时间', icon: 'none' })
  if (Number(user.value.balance || 0) < Number(estimateFee.value)) return uni.showToast({ title: '账户余额不足，请先充值', icon: 'none' })
  const expectArrive = `${form.value.arriveDate}T${form.value.arriveTime}:00`
  submitting.value = true
  try {
    const res = await orderApi.create({
      stationId: Number(stationId.value),
      expectArrive,
      durationHours: form.value.durationHours,
      portType: form.value.portType,
      pileId: form.value.pileId,
    })
    if (res.code === 200) {
      uni.showToast({ title: `预约成功，密码 ${res.data.password}`, icon: 'none' })
      setTimeout(() => uni.redirectTo({ url: `/pages/order/detail?id=${res.data.id}` }), 1200)
    }
  } finally {
    submitting.value = false
  }
}

onLoad((opts) => {
  stationId.value = opts.stationId
  if (opts.hours) {
    const h = Number(opts.hours)
    if (h >= 1 && h <= 6) form.value.durationHours = h
  }
})
onMounted(loadData)
onShow(() => {
  if (loaded.value) refreshPiles()
  startRefresh()
})
onHide(stopRefresh)
onUnmounted(stopRefresh)
</script>

<style scoped>
.label { font-size: 26rpx; color: #6b7280; margin: 16rpx 0 12rpx; }
.chip-row { display: flex; flex-wrap: wrap; gap: 16rpx; }
.chip {
  padding: 14rpx 30rpx; background: #f5f7fa; border-radius: 12rpx; font-size: 26rpx; color: #6b7280;
}
.chip.active { background: #e8f7f2; color: #0ea77b; border: 1rpx solid #0ea77b; }
.pile-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16rpx; margin-top: 16rpx; }
.pile-chip { border: 1rpx solid #eceef2; border-radius: 12rpx; padding: 18rpx 8rpx; text-align: center; background: #fff; }
.pile-chip.active { border-color: #0ea77b; background: #e8f7f2; }
.pile-chip.busy { background: #fdf6ec; border-color: #f5dab1; }
.pile-chip.reserved { background: #ecf5ff; border-color: #b6d8fb; }
.pile-chip.reserved .chip-no, .pile-chip.reserved .chip-status { color: #409eff; }
.pile-chip.fault { background: #fef0f0; border-color: #fbc4c4; }
.pile-tip { font-size: 20rpx; color: #9ca3af; margin-top: 14rpx; line-height: 1.5; }
.reserved-text { color: #409eff; }
.chip-no { font-size: 24rpx; font-weight: 600; color: #111827; }
.chip-status { font-size: 20rpx; color: #9ca3af; margin-top: 6rpx; }
.station-name { font-size: 32rpx; font-weight: 700; color: #111827; }
.station-addr { font-size: 24rpx; color: #9ca3af; margin: 12rpx 0; }
.station-meta { font-size: 24rpx; color: #6b7280; }
.fee-total { display: flex; justify-content: space-between; align-items: center; margin: 16rpx 0; }
.fee-total .v-bold { font-size: 34rpx; color: #f56c6c; }
.tip { font-size: 22rpx; color: #9ca3af; line-height: 1.6; margin: 12rpx 0; }
.balance-line { font-size: 26rpx; color: #6b7280; margin: 12rpx 0 20rpx; }
</style>
