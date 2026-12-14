<template>
  <view class="support-page">
    <NavBar title="在线客服" />
    <view class="status-bar">
      <text>当前接待：{{ statusText }}</text>
      <view class="bar-ops">
        <button v-if="status !== 'human'" class="btn-plain btn-sm" @click="switchHuman">转人工</button>
        <button v-if="status !== 'closed'" class="btn-plain btn-sm" @click="closeSession">结束会话</button>
      </view>
    </view>

    <scroll-view scroll-y class="msg-list" :scroll-top="scrollTop">
      <view v-for="m in messages" :key="m.id" class="msg-row" :class="m.sender === 'user' ? 'right' : 'left'">
        <view class="bubble" :class="m.sender === 'user' ? 'b-user' : 'b-other'">
          <view class="b-content">{{ m.content }}</view>
          <view class="b-time">{{ m.createTime }}</view>
        </view>
      </view>
      <view v-if="sending" class="msg-row left">
        <view class="bubble b-other">
          <view class="b-content typing">正在输入…</view>
        </view>
      </view>
      <view v-if="messages.length === 0 && !sending" class="empty">开始咨询吧</view>
    </scroll-view>

    <!-- 输入区 -->
    <view class="input-bar">
      <input class="msg-input" v-model="draft" :disabled="sending" placeholder="请输入咨询内容" placeholder-class="ph" confirm-type="send" @confirm="send" />
      <button class="btn-primary btn-sm" :disabled="sending" @click="send">发送</button>
    </view>

    <!-- 评分弹层 -->
    <view v-if="rateShow" class="overlay" @click="rateShow = false">
      <view class="dialog" @click.stop>
        <view class="dialog-title">为本次服务评分</view>
        <view class="stars">
          <text v-for="n in 5" :key="n" class="star" :class="{ on: n <= score }" @click="score = n">★</text>
        </view>
        <textarea class="textarea" v-model="comment" maxlength="200" placeholder="留言备注（可选）" placeholder-class="ph" />
        <view class="dialog-ops">
          <button class="btn-plain" @click="rateShow = false">跳过</button>
          <button class="btn-primary" @click="submitRate">提交评价</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { supportApi } from '../../api'

const messages = ref([])
const status = ref('ai')
const statusText = ref('智能客服')
const rating = ref(null)
const draft = ref('')
const scrollTop = ref(0)
const rateShow = ref(false)
const score = ref(5)
const comment = ref('')
const sending = ref(false)

const applyPayload = (data) => {
  messages.value = data.messages || []
  status.value = data.status
  statusText.value = data.statusText
  rating.value = data.rating
  setTimeout(() => { scrollTop.value = messages.value.length * 120 }, 100)
}

const load = async () => {
  try {
    const res = await supportApi.session()
    if (res.code === 200) applyPayload(res.data)
  } catch (e) { /* 静默 */ }
}

const send = async () => {
  const content = draft.value.trim()
  if (!content || sending.value) return
  draft.value = ''
  sending.value = true
  try {
    const res = await supportApi.send(content)
    if (res.code === 200) applyPayload(res.data)
  } catch (e) {
    uni.showToast({ title: '回复超时，请稍后再试', icon: 'none' })
  } finally {
    sending.value = false
  }
}

const switchHuman = async () => {
  const res = await supportApi.switchHuman()
  if (res.code === 200) { applyPayload(res.data); uni.showToast({ title: '正在转接人工', icon: 'none' }) }
}

const closeSession = async () => {
  const res = await supportApi.close()
  if (res.code === 200) {
    applyPayload(res.data)
    if (!rating.value) rateShow.value = true
  }
}

const submitRate = async () => {
  const res = await supportApi.rate(score.value, comment.value)
  if (res.code === 200) {
    uni.showToast({ title: '感谢评价', icon: 'success' })
    rateShow.value = false
    applyPayload(res.data)
  }
}

onShow(load)
</script>

<style scoped>
.support-page { height: 100vh; display: flex; flex-direction: column; }
.status-bar { display: flex; justify-content: space-between; align-items: center; padding: 20rpx 24rpx; background: #fff; font-size: 24rpx; color: #6b7280; }
.bar-ops { display: flex; gap: 12rpx; }
.msg-list { flex: 1; padding: 24rpx; box-sizing: border-box; }
.msg-row { display: flex; margin-bottom: 24rpx; }
.msg-row.right { justify-content: flex-end; }
.msg-row.left { justify-content: flex-start; }
.bubble { max-width: 70%; border-radius: 18rpx; padding: 18rpx 22rpx; }
.b-user { background: #0ea77b; color: #fff; }
.b-other { background: #fff; color: #111827; }
.b-content { font-size: 28rpx; line-height: 1.5; }
.b-content.typing { color: #9ca3af; }
.b-time { font-size: 18rpx; opacity: 0.6; margin-top: 8rpx; }
.input-bar { display: flex; gap: 16rpx; padding: 20rpx 24rpx; background: #fff; }
.msg-input { flex: 1; background: #f5f7fa; border-radius: 14rpx; padding: 20rpx 24rpx; font-size: 28rpx; }
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.dialog { width: 82%; background: #fff; border-radius: 24rpx; padding: 32rpx; }
.dialog-title { font-size: 30rpx; font-weight: 700; margin-bottom: 24rpx; }
.stars { display: flex; gap: 16rpx; justify-content: center; margin-bottom: 24rpx; }
.star { font-size: 48rpx; color: #d8dce0; }
.star.on { color: #f5a623; }
.textarea { background: #f5f7fa; border-radius: 14rpx; padding: 22rpx 24rpx; font-size: 28rpx; height: 160rpx; box-sizing: border-box; }
.dialog-ops { display: flex; gap: 16rpx; margin-top: 24rpx; }
.dialog-ops .btn-primary, .dialog-ops .btn-plain { flex: 1; }
</style>
