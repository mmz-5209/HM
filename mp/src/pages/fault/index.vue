<template>
  <view>
    <NavBar title="故障报修" />
    <view class="page-pad">
    <!-- 提交报修 -->
    <view class="card">
      <view class="card-title">提交报修</view>

      <view class="field">
        <view class="label">选择站点</view>
        <picker :range="stations" range-key="name" @change="onStationChange">
          <view class="input">{{ stationName || '请选择充电站' }}</view>
        </picker>
      </view>

      <view class="field">
        <view class="label">桩位编号（可选）</view>
        <picker :range="piles" range-key="deviceNo" @change="onPileChange">
          <view class="input">{{ pileName || '不选则默认为该站桩位' }}</view>
        </picker>
      </view>

      <view class="field">
        <view class="label">故障类型</view>
        <picker :range="typeOptions" @change="onTypeChange">
          <view class="input">{{ form.type }}</view>
        </picker>
      </view>

      <view class="field">
        <view class="label">问题描述</view>
        <textarea class="textarea" v-model="form.desc" maxlength="200"
          placeholder="请描述具体现象，例如：插枪后无反应，屏幕显示离线" placeholder-class="ph" />
      </view>

      <button class="btn-primary" :loading="submitting" @click="submit">提交报修工单</button>
    </view>

    <!-- 我的报修记录 -->
    <view class="card">
      <view class="card-title">我的报修记录</view>
      <view v-for="t in tickets" :key="t.id" class="ticket">
        <view class="ticket-head">
          <view class="ticket-no">{{ t.ticketNo }}</view>
          <text class="tag" :class="statusTag(t.status)">{{ t.statusText }}</text>
        </view>
        <view class="ticket-meta">{{ t.stationName }} · {{ t.pileNo || '-' }} · {{ t.type }}</view>
        <view class="ticket-desc">{{ t.desc }}</view>
        <view class="ticket-time">{{ t.reportTime }}</view>
      </view>
      <view v-if="tickets.length === 0" class="empty">暂无报修记录</view>
    </view>
    </view>
  </view>
  <SupportFab />
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { stationApi, faultApi } from '../../api'

const stations = ref([])
const piles = ref([])
const tickets = ref([])
const typeOptions = ['充电异常', '枪头损坏', '屏幕故障', '无法启动', '其他问题']
const form = ref({ stationId: null, pileId: null, type: '充电异常', desc: '' })
const stationName = ref('')
const pileName = ref('')
const submitting = ref(false)

const statusTag = (s) => s === 'done' ? 'tag-green' : s === 'processing' ? 'tag-warn' : 'tag-info'

const onStationChange = async (e) => {
  const s = stations.value[Number(e.detail.value)]
  form.value.stationId = s.id
  stationName.value = s.name
  form.value.pileId = null
  pileName.value = ''
  const res = await stationApi.piles(s.id)
  piles.value = res.code === 200 ? res.data : []
}
const onPileChange = (e) => {
  const p = piles.value[Number(e.detail.value)]
  form.value.pileId = p.id
  pileName.value = `${p.deviceNo}（${p.statusText}）`
}
const onTypeChange = (e) => { form.value.type = typeOptions[Number(e.detail.value)] }

const load = async () => {
  try {
    const sRes = await stationApi.list('')
    if (sRes.code === 200) stations.value = sRes.data
    const tRes = await faultApi.list()
    if (tRes.code === 200) tickets.value = tRes.data || []
  } catch (e) { /* 静默 */ }
}

const submit = async () => {
  if (!form.value.stationId) return uni.showToast({ title: '请选择充电站', icon: 'none' })
  if (!form.value.desc.trim()) return uni.showToast({ title: '请填写问题描述', icon: 'none' })
  submitting.value = true
  try {
    const res = await faultApi.submit({ ...form.value })
    if (res.code === 200) {
      uni.showToast({ title: `已提交，工单 ${res.data.ticketNo}`, icon: 'none' })
      form.value.desc = ''
      load()
    }
  } finally { submitting.value = false }
}

onShow(load)
</script>

<style scoped>
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.textarea { background: #f5f7fa; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx; height: 180rpx; box-sizing: border-box; }
.ticket { padding: 22rpx 0; border-bottom: 1rpx solid #eceef2; }
.ticket:last-child { border-bottom: none; }
.ticket-head { display: flex; justify-content: space-between; align-items: center; }
.ticket-no { font-size: 24rpx; color: #6b7280; }
.ticket-meta { font-size: 26rpx; color: #111827; margin: 12rpx 0 8rpx; }
.ticket-desc { font-size: 24rpx; color: #6b7280; }
.ticket-time { font-size: 22rpx; color: #9ca3af; margin-top: 8rpx; }
</style>
