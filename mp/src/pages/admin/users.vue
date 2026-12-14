<template>
  <view>
    <NavBar title="用户管理" />
    <view class="page-pad">
    <view class="search-bar">
      <input class="search-input" v-model="keyword" placeholder="按手机号搜索" placeholder-class="ph" confirm-type="search" @confirm="load" />
      <button class="btn-plain btn-sm" @click="load">搜索</button>
    </view>

    <view v-for="u in list" :key="u.id" class="card user-card">
      <view class="user-head">
        <view class="avatar">{{ (u.nickname || 'U').slice(0, 1) }}</view>
        <view class="user-main">
          <view class="user-name">{{ u.nickname || u.username || '未设置' }}
            <text class="tag" :class="u.status === 1 ? 'tag-green' : 'tag-red'">{{ u.statusText }}</text>
          </view>
          <view class="user-sub">{{ u.phone }} · 积分 {{ u.carbonPoints || 0 }}</view>
        </view>
      </view>
      <view class="user-meta">
        <text>余额 ￥{{ Number(u.balance || 0).toFixed(2) }}</text>
        <text>注册 {{ (u.createTime || '').slice(0, 10) }}</text>
      </view>
      <view class="ops">
        <button class="btn-plain btn-sm" @click="openEdit(u)">编辑</button>
        <button :class="u.status === 1 ? 'btn-danger btn-sm' : 'btn-primary btn-sm'" @click="toggleStatus(u)">
          {{ u.status === 1 ? '禁用' : '启用' }}
        </button>
      </view>
    </view>
    <view v-if="list.length === 0" class="empty">暂无用户</view>

    <!-- 编辑弹层 -->
    <view v-if="editShow" class="overlay" @click="editShow = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">编辑用户</view>
        <view class="field">
          <view class="label">昵称</view>
          <input class="input" v-model="editForm.nickname" placeholder="昵称" placeholder-class="ph" />
        </view>
        <view class="field">
          <view class="label">账户余额（元）</view>
          <input class="input" type="number" v-model="editForm.balance" placeholder="余额" placeholder-class="ph" />
        </view>
        <view class="dialog-ops">
          <button class="btn-plain" @click="editShow = false">取消</button>
          <button class="btn-primary" :loading="saving" @click="saveEdit">保存</button>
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
const editShow = ref(false)
const saving = ref(false)
const editForm = ref({ id: null, nickname: '', balance: 0 })

const load = async () => {
  try {
    const res = await adminApi.users({ phone: keyword.value.trim(), size: 50 })
    if (res.code === 200) list.value = res.data.list || []
  } catch (e) { /* 静默 */ }
}

const toggleStatus = (u) => {
  const next = u.status === 1 ? 0 : 1
  uni.showModal({
    title: next === 1 ? '启用用户' : '禁用用户', content: `确认${next === 1 ? '启用' : '禁用'} ${u.phone}？`,
    success: async (r) => {
      if (!r.confirm) return
      const res = await adminApi.setUserStatus(u.id, next)
      if (res.code === 200) { uni.showToast({ title: '操作成功', icon: 'success' }); load() }
    },
  })
}

const openEdit = (u) => {
  editForm.value = { id: u.id, nickname: u.nickname || '', balance: u.balance || 0 }
  editShow.value = true
}
const saveEdit = async () => {
  saving.value = true
  try {
    const res = await adminApi.updateUser(editForm.value.id, {
      nickname: editForm.value.nickname,
      balance: Number(editForm.value.balance),
    })
    if (res.code === 200) { uni.showToast({ title: '已更新', icon: 'success' }); editShow.value = false; load() }
  } finally { saving.value = false }
}

onMounted(load)
</script>

<style scoped>
.search-bar { display: flex; gap: 16rpx; margin-bottom: 24rpx; }
.search-input { flex: 1; background: #fff; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx; }
.user-card { padding: 28rpx; }
.user-head { display: flex; gap: 20rpx; }
.avatar { width: 76rpx; height: 76rpx; border-radius: 50%; background: #e8f7f2; color: #0ea77b; display: flex; align-items: center; justify-content: center; font-size: 28rpx; font-weight: 700; }
.user-main { flex: 1; }
.user-name { font-size: 28rpx; font-weight: 600; color: #111827; display: flex; gap: 12rpx; align-items: center; }
.user-sub { font-size: 22rpx; color: #9ca3af; margin-top: 6rpx; }
.user-meta { display: flex; justify-content: space-between; font-size: 24rpx; color: #6b7280; margin: 18rpx 0; }
.ops { display: flex; justify-content: flex-end; gap: 16rpx; }
.label { font-size: 26rpx; color: #6b7280; margin-bottom: 12rpx; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 82%; background: #fff; border-radius: 24rpx; padding: 32rpx; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 24rpx; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
