<template>
  <view>
    <NavBar title="桩位管理" />
    <view class="page-pad">
    <view class="bar">
      <picker :range="stations" range-key="name" @change="onStation" class="picker">
        <view class="picker-text">{{ stationName || '全部站点' }}</view>
      </picker>
      <button class="btn-primary btn-sm" @click="openAdd">新增桩位</button>
    </view>

    <view v-for="p in list" :key="p.id" class="card pile-card">
      <view class="pile-head">
        <view class="pile-no">{{ p.deviceNo }}
          <text class="tag" :class="statusTag(p.status)">{{ p.statusText }}</text>
        </view>
        <view class="pile-type">{{ p.pileType }} · {{ p.power }}kW</view>
      </view>
      <view class="pile-meta">单价 ￥{{ p.price }}/度</view>
      <view class="ops">
        <button v-for="opt in statusOptions" :key="opt.v" class="btn-plain btn-sm" @click="setStatus(p, opt.v)">{{ opt.label }}</button>
      </view>
    </view>
    <view v-if="list.length === 0" class="empty">暂无桩位</view>

    <!-- 新增弹层 -->
    <view v-if="formShow" class="overlay" @click="formShow = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">新增桩位</view>
        <view class="field"><view class="label">设备编号</view><input class="input" v-model="form.deviceNo" placeholder="如 A01" /></view>
        <view class="field"><view class="label">桩型</view>
          <view class="chip-row">
            <view v-for="t in ['快充', '慢充']" :key="t" class="chip" :class="{ active: form.pileType === t }" @click="form.pileType = t">{{ t }}</view>
          </view>
        </view>
        <view class="field-row">
          <view class="field half"><view class="label">功率(kW)</view><input class="input" type="digit" v-model="form.power" /></view>
          <view class="field half"><view class="label">单价(元/度)</view><input class="input" type="digit" v-model="form.price" /></view>
        </view>
        <view class="dialog-ops">
          <button class="btn-plain" @click="formShow = false">取消</button>
          <button class="btn-primary" :loading="saving" @click="save">保存</button>
        </view>
      </view>
    </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { adminApi, stationApi } from '../../api'

const list = ref([])
const stations = ref([])
const stationId = ref(null)
const stationName = ref('')
const formShow = ref(false)
const saving = ref(false)
const form = ref({ deviceNo: '', pileType: '快充', power: 60, price: 1.2 })

const statusOptions = [
  { v: 0, label: '空闲' }, { v: 1, label: '充电中' }, { v: 2, label: '故障' }, { v: 3, label: '离线' },
  { v: 4, label: '已预约' },
]
const statusTag = (s) => ['tag-green', 'tag-warn', 'tag-red', 'tag-info', 'tag-blue'][s] || 'tag-info'

const load = async () => {
  try {
    const res = await adminApi.piles(stationId.value)
    if (res.code === 200) list.value = res.data || []
  } catch (e) { /* 静默 */ }
}

const loadStations = async () => {
  try {
    const res = await stationApi.list('')
    if (res.code === 200) {
      stations.value = res.data || []
      const matched = stations.value.find(s => s.id === stationId.value)
      if (matched) stationName.value = matched.name
    }
  } catch (e) { /* 静默 */ }
}

const onStation = (e) => {
  const s = stations.value[Number(e.detail.value)]
  stationId.value = s.id
  stationName.value = s.name
  load()
}

const openAdd = () => {
  form.value = { deviceNo: '', pileType: '快充', power: 60, price: 1.2 }
  formShow.value = true
}
const save = async () => {
  if (!stationId.value) return uni.showToast({ title: '请先选择所属站点', icon: 'none' })
  if (!form.value.deviceNo) return uni.showToast({ title: '请输入设备编号', icon: 'none' })
  saving.value = true
  try {
    const res = await adminApi.addPile({ stationId: stationId.value, ...form.value })
    if (res.code === 200) { uni.showToast({ title: '已添加', icon: 'success' }); formShow.value = false; load() }
  } finally { saving.value = false }
}

const setStatus = (p, status) => {
  adminApi.setPileStatus(p.id, status).then(res => { if (res.code === 200) { uni.showToast({ title: '状态已更新', icon: 'none' }); load() } })
}

onLoad((opts) => { if (opts.stationId) stationId.value = Number(opts.stationId) })
onMounted(() => { loadStations(); load() })
</script>

<style scoped>
.bar { display: flex; gap: 16rpx; margin-bottom: 24rpx; align-items: center; }
.picker { flex: 1; background: #fff; border-radius: 14rpx; padding: 22rpx 24rpx; }
.picker-text { font-size: 28rpx; color: #111827; }
.pile-card { padding: 28rpx; }
.pile-head { display: flex; justify-content: space-between; align-items: center; }
.pile-no { font-size: 28rpx; font-weight: 600; color: #111827; display: flex; gap: 12rpx; align-items: center; }
.pile-type { font-size: 24rpx; color: #6b7280; }
.pile-meta { font-size: 24rpx; color: #6b7280; margin: 16rpx 0; }
.ops { display: flex; flex-wrap: wrap; gap: 12rpx; }
.field-row { display: flex; gap: 16rpx; }
.field.half { flex: 1; }
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.chip-row { display: flex; gap: 16rpx; }
.chip { padding: 12rpx 28rpx; background: #f5f7fa; border-radius: 12rpx; font-size: 26rpx; color: #6b7280; }
.chip.active { background: #e8f7f2; color: #0ea77b; border: 1rpx solid #0ea77b; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 82%; background: #fff; border-radius: 24rpx; padding: 32rpx; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 24rpx; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
