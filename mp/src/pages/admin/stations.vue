<template>
  <view>
    <NavBar title="站点管理" />
    <view class="page-pad">
    <view class="bar">
      <input class="search-input" v-model="keyword" placeholder="搜索站点名称/地址" placeholder-class="ph" confirm-type="search" @confirm="load" />
      <button class="btn-primary btn-sm" @click="openAdd">新增站点</button>
    </view>

    <view v-for="s in list" :key="s.id" class="card st-card">
      <view class="st-head">
        <view class="st-name">{{ s.name }}
          <text class="tag" :class="s.status === 1 ? 'tag-green' : 'tag-red'">{{ s.status === 1 ? '营业中' : '已下线' }}</text>
        </view>
      </view>
      <view class="st-meta">空闲 {{ s.freePiles }}/{{ s.totalPiles }} 桩 · ￥{{ s.price }}/度 · {{ s.power }}kW</view>
      <view class="st-addr">{{ s.address }}</view>
      <view class="ops">
        <button class="btn-plain btn-sm" @click="goPiles(s.id)">桩位</button>
        <button class="btn-plain btn-sm" @click="openEdit(s)">编辑</button>
        <button :class="s.status === 1 ? 'btn-plain btn-sm' : 'btn-primary btn-sm'" @click="toggleStatus(s)">
          {{ s.status === 1 ? '下线' : '上线' }}
        </button>
        <button class="btn-danger btn-sm" @click="remove(s)">删除</button>
      </view>
    </view>
    <view v-if="list.length === 0" class="empty">暂无站点</view>

    <!-- 新增/编辑弹层 -->
    <view v-if="formShow" class="overlay" @click="formShow = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">{{ editing ? '编辑站点' : '新增站点' }}</view>
        <scroll-view scroll-y class="dialog-body">
          <view class="field"><view class="label">站点名称</view><input class="input" v-model="form.name" placeholder="名称" placeholder-class="ph" /></view>
          <view class="field"><view class="label">详细地址</view><input class="input" v-model="form.address" placeholder="地址" placeholder-class="ph" /></view>
          <view class="field-row">
            <view class="field half"><view class="label">经度</view><input class="input" type="digit" v-model="form.lng" placeholder="经度" /></view>
            <view class="field half"><view class="label">纬度</view><input class="input" type="digit" v-model="form.lat" placeholder="纬度" /></view>
          </view>
          <view class="field"><view class="label">开放时间</view><input class="input" v-model="form.openTime" placeholder="如 24 小时" /></view>
          <template v-if="!editing">
            <view class="field-row">
              <view class="field half"><view class="label">快充桩数</view><input class="input" type="number" v-model="form.fastCount" /></view>
              <view class="field half"><view class="label">慢充桩数</view><input class="input" type="number" v-model="form.slowCount" /></view>
            </view>
          </template>
          <view class="field-row">
            <view class="field half"><view class="label">快充功率(kW)</view><input class="input" type="digit" v-model="form.fastPower" /></view>
            <view class="field half"><view class="label">慢充功率(kW)</view><input class="input" type="digit" v-model="form.slowPower" /></view>
          </view>
          <view class="field-row">
            <view class="field half"><view class="label">快充单价</view><input class="input" type="digit" v-model="form.fastPrice" /></view>
            <view class="field half"><view class="label">慢充单价</view><input class="input" type="digit" v-model="form.slowPrice" /></view>
          </view>
        </scroll-view>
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
import { adminApi } from '../../api'

const list = ref([])
const keyword = ref('')
const formShow = ref(false)
const editing = ref(false)
const saving = ref(false)
const editId = ref(null)
const form = ref({})

const blank = () => ({
  name: '', address: '', lng: '', lat: '', openTime: '24 小时',
  fastCount: 1, slowCount: 0, fastPower: 60, slowPower: 7, fastPrice: 1.2, slowPrice: 1.0,
})

const load = async () => {
  try {
    const res = await adminApi.stations(keyword.value.trim())
    if (res.code === 200) list.value = res.data || []
  } catch (e) { /* 静默 */ }
}

const openAdd = () => { editing.value = false; editId.value = null; form.value = blank(); formShow.value = true }
const openEdit = (s) => {
  editing.value = true; editId.value = s.id
  form.value = { name: s.name, address: s.address, lng: s.lng || '', lat: s.lat || '', openTime: s.openTime || '', fastPower: 60, slowPower: 7, fastPrice: s.price, slowPrice: s.price }
  formShow.value = true
}

const save = async () => {
  if (!form.value.name || !form.value.address) return uni.showToast({ title: '请填写名称和地址', icon: 'none' })
  saving.value = true
  try {
    const payload = { ...form.value }
    const res = editing.value ? await adminApi.editStation(editId.value, payload) : await adminApi.addStation(payload)
    if (res.code === 200) { uni.showToast({ title: '已保存', icon: 'success' }); formShow.value = false; load() }
  } finally { saving.value = false }
}

const toggleStatus = (s) => {
  const next = s.status === 1 ? 0 : 1
  adminApi.setStationStatus(s.id, next).then(res => { if (res.code === 200) { uni.showToast({ title: '操作成功', icon: 'success' }); load() } })
}
const remove = (s) => {
  uni.showModal({
    title: '删除站点', content: `确认删除站点「${s.name}」？关联桩位将一并移除。`, confirmText: '删除', confirmColor: '#f56c6c',
    success: async (r) => {
      if (!r.confirm) return
      const res = await adminApi.deleteStation(s.id)
      if (res.code === 200) { uni.showToast({ title: '已删除', icon: 'success' }); load() }
    },
  })
}
const goPiles = (id) => uni.navigateTo({ url: `/pages/admin/piles?stationId=${id}` })

onMounted(load)
</script>

<style scoped>
.bar { display: flex; gap: 16rpx; margin-bottom: 24rpx; }
.search-input { flex: 1; background: #fff; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx; }
.st-card { padding: 28rpx; }
.st-head { display: flex; justify-content: space-between; align-items: center; }
.st-name { font-size: 28rpx; font-weight: 600; color: #111827; display: flex; gap: 12rpx; align-items: center; }
.st-meta { font-size: 24rpx; color: #6b7280; margin: 16rpx 0 8rpx; }
.st-addr { font-size: 22rpx; color: #9ca3af; margin-bottom: 20rpx; }
.ops { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 12rpx; }
.field-row { display: flex; gap: 16rpx; }
.field.half { flex: 1; }
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 88%; background: #fff; border-radius: 24rpx; padding: 32rpx; max-height: 80vh; display: flex; flex-direction: column; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 20rpx; }
.dialog-body { max-height: 50vh; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
