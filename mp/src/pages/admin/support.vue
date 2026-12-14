<template>
  <view class="support-page">
    <NavBar title="客服会话" />
    <!-- 会话列表 -->
    <view v-if="!current" class="page-pad">
      <view v-for="s in sessions" :key="s.id" class="card session" @click="openSession(s)">
        <view class="avatar">{{ (s.nickname || 'U').slice(0, 1) }}</view>
        <view class="session-main">
          <view class="session-head">
            <text class="session-name">{{ s.nickname }}</text>
            <text class="session-time">{{ s.lastTime }}</text>
          </view>
          <view class="session-last">{{ s.lastMsg }}</view>
          <view class="session-meta">
            <text class="tag" :class="statusTag(s.status)">{{ s.statusText }}</text>
            <text v-if="s.rating" class="rating">评分 {{ s.rating }} 星</text>
          </view>
        </view>
        <view v-if="s.unreadAdmin" class="badge">{{ s.unreadAdmin }}</view>
      </view>
      <view v-if="sessions.length === 0" class="empty">暂无客服会话</view>
    </view>

    <!-- 对话视图 -->
    <view v-else class="chat-view">
      <view class="chat-head">
        <button class="btn-plain btn-sm" @click="back">返回</button>
        <view class="chat-user">
          <text class="cu-name">{{ current.nickname }}</text>
          <text class="cu-phone">{{ current.phone }}</text>
        </view>
        <button v-if="current.status !== 'closed'" class="btn-danger btn-sm" @click="closeSession">结束</button>
      </view>

      <scroll-view scroll-y class="msg-list" :scroll-top="scrollTop">
        <view v-for="m in messages" :key="m.id" class="msg-row" :class="m.sender === 'admin' ? 'right' : 'left'">
          <view class="bubble" :class="m.sender === 'admin' ? 'b-admin' : 'b-other'">
            <view class="b-content">{{ m.content }}</view>
            <view class="b-time">{{ m.createTime }}</view>
          </view>
        </view>
        <view v-if="messages.length === 0" class="empty">暂无消息</view>
      </scroll-view>

      <view class="input-bar">
        <input class="msg-input" v-model="draft" placeholder="输入回复内容" placeholder-class="ph" confirm-type="send" @confirm="reply" />
        <button class="btn-primary btn-sm" @click="reply">发送</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api'

const sessions = ref([])
const current = ref(null)
const messages = ref([])
const draft = ref('')
const scrollTop = ref(0)

const statusTag = (s) => s === 'human' ? 'tag-green' : s === 'closed' ? 'tag-info' : 'tag-warn'

const loadSessions = async () => {
  try {
    const res = await adminApi.supportSessions()
    if (res.code === 200) sessions.value = res.data.list || []
  } catch (e) { /* 静默 */ }
}

const openSession = async (s) => {
  current.value = s
  const res = await adminApi.supportMessages(s.id)
  if (res.code === 200) { messages.value = res.data.messages || []; scrollBottom() }
}

const back = () => { current.value = null; messages.value = []; loadSessions() }

const reply = async () => {
  const content = draft.value.trim()
  if (!content) return
  draft.value = ''
  const res = await adminApi.supportReply(current.value.id, content)
  if (res.code === 200) { messages.value = res.data.messages || []; scrollBottom() }
}

const closeSession = () => {
  uni.showModal({
    title: '结束会话', content: '确认结束本次客服会话？', confirmText: '结束',
    success: async (r) => {
      if (!r.confirm) return
      const res = await adminApi.supportClose(current.value.id)
      if (res.code === 200) { uni.showToast({ title: '会话已结束', icon: 'success' }); back() }
    },
  })
}

const scrollBottom = () => setTimeout(() => { scrollTop.value = messages.value.length * 120 }, 100)

onMounted(loadSessions)
</script>

<style scoped>
.support-page { height: 100vh; display: flex; flex-direction: column; }
.session { display: flex; gap: 20rpx; padding: 28rpx; position: relative; }
.avatar { width: 76rpx; height: 76rpx; border-radius: 50%; background: #e8f7f2; color: #0ea77b; display: flex; align-items: center; justify-content: center; font-size: 28rpx; font-weight: 700; }
.session-main { flex: 1; }
.session-head { display: flex; justify-content: space-between; }
.session-name { font-size: 28rpx; font-weight: 600; color: #111827; }
.session-time { font-size: 22rpx; color: #9ca3af; }
.session-last { font-size: 24rpx; color: #6b7280; margin: 8rpx 0; }
.session-meta { display: flex; gap: 16rpx; align-items: center; }
.rating { font-size: 22rpx; color: #f5a623; }
.badge { position: absolute; top: 20rpx; right: 20rpx; min-width: 32rpx; height: 32rpx; border-radius: 999rpx; background: #f56c6c; color: #fff; font-size: 20rpx; display: flex; align-items: center; justify-content: center; padding: 0 8rpx; }

.chat-view { flex: 1; display: flex; flex-direction: column; }
.chat-head { display: flex; align-items: center; gap: 20rpx; padding: 20rpx 24rpx; background: #fff; }
.chat-user { flex: 1; display: flex; flex-direction: column; }
.cu-name { font-size: 28rpx; font-weight: 600; color: #111827; }
.cu-phone { font-size: 22rpx; color: #9ca3af; }
.msg-list { flex: 1; padding: 24rpx; box-sizing: border-box; }
.msg-row { display: flex; margin-bottom: 24rpx; }
.msg-row.right { justify-content: flex-end; }
.msg-row.left { justify-content: flex-start; }
.bubble { max-width: 70%; border-radius: 18rpx; padding: 18rpx 22rpx; }
.b-admin { background: #0ea77b; color: #fff; }
.b-other { background: #fff; color: #111827; }
.b-content { font-size: 28rpx; line-height: 1.5; }
.b-time { font-size: 18rpx; opacity: 0.6; margin-top: 8rpx; }
.input-bar { display: flex; gap: 16rpx; padding: 20rpx 24rpx; background: #fff; }
.msg-input { flex: 1; background: #f5f7fa; border-radius: 14rpx; padding: 20rpx 24rpx; font-size: 28rpx; }
</style>
