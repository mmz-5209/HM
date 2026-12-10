<template>
  <!-- 右下角悬浮客服入口 -->
  <div class="support-widget">
    <transition name="chat-pop">
      <div v-if="open" class="chat-panel">
        <div class="chat-head">
          <div class="head-left">
            <span class="head-title">在线客服</span>
            <el-tag size="small" :type="status === 'human' ? 'success' : 'info'">{{ statusText }}</el-tag>
          </div>
          <div class="head-right">
            <el-button v-if="status !== 'closed'" size="small" plain @click="closeChat">结束对话</el-button>
            <el-icon class="close-icon" @click="open = false"><Close /></el-icon>
          </div>
        </div>

        <div ref="msgBox" class="msg-list">
          <div v-for="m in messages" :key="m.id" class="msg-row" :class="m.sender === 'user' ? 'right' : 'left'">
            <div class="msg-bubble" :class="bubbleClass(m.sender)">
              <div class="msg-who">{{ whoLabel(m.sender) }}</div>
              <div class="msg-content">{{ m.content }}</div>
              <div class="msg-time">{{ m.createTime }}</div>
            </div>
          </div>
          <div v-if="thinking" class="msg-row left">
            <div class="msg-bubble robot">
              <div class="msg-who">智能客服</div>
              <div class="msg-content typing">正在输入…</div>
            </div>
          </div>
          <div v-if="!messages.length && !thinking" class="msg-empty">暂无消息</div>
        </div>

        <div v-if="status === 'closed' && !skipped" class="rate-box">
          <template v-if="!rated">
            <div class="rate-title">本次服务体验如何？</div>
            <el-rate v-model="rateScore" />
            <el-input v-model="rateComment" placeholder="留下评语（可选）" maxlength="200" />
            <div class="rate-actions">
              <el-button type="primary" size="small" :disabled="!rateScore" @click="submitRate">提交评价</el-button>
              <el-button size="small" plain @click="skipRate">暂不评价</el-button>
            </div>
          </template>
          <div v-else class="rated">
            <el-rate :model-value="rating" disabled />
            <div v-if="ratingComment" class="rated-comment">{{ ratingComment }}</div>
          </div>
        </div>

        <div class="chat-foot">
          <div class="quick">
            <el-button v-if="status !== 'human'" size="small" plain type="primary" @click="toHuman">转人工客服</el-button>
            <el-button v-for="q in quickQuestions" :key="q" size="small" plain @click="quickSend(q)">{{ q }}</el-button>
          </div>
          <div class="input-row">
            <el-input v-model="input" placeholder="请输入您的问题" clearable @keyup.enter="send" />
            <el-button type="primary" :disabled="!input.trim() || sending" @click="send">发送</el-button>
          </div>
        </div>
      </div>
    </transition>

    <div v-if="!open" class="fab-wrap">
      <el-badge :value="unread" :hidden="unread === 0" class="fab-badge">
        <div class="fab" @click="toggle">
          <el-icon><Headset /></el-icon>
          <span>客服</span>
        </div>
      </el-badge>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { supportApi } from '../api'

const open = ref(false)
const messages = ref([])
const status = ref('ai')
const statusText = ref('智能客服')
const input = ref('')
const sending = ref(false)
const thinking = ref(false)
const unread = ref(0)
const rating = ref(null)
const ratingComment = ref('')
const rated = ref(false)
const skipped = ref(false)
const rateScore = ref(0)
const rateComment = ref('')
const msgBox = ref(null)
let timer = null
let unreadTimer = null

const quickQuestions = ['怎么预约', '充电费用', '故障报修', '如何退款']

const whoLabel = (sender) => ({ user: '我', admin: '人工客服', ai: '智能客服' }[sender] || '客服')
const bubbleClass = (sender) => ({ user: 'self', admin: 'admin', ai: 'robot' }[sender] || 'other')

const load = async () => {
  try {
    const r = await supportApi.session()
    if (r.code === 200) {
      messages.value = r.data.messages
      status.value = r.data.status
      statusText.value = r.data.statusText
      rating.value = r.data.rating
      ratingComment.value = r.data.ratingComment
      rated.value = !!r.data.rating
      skipped.value = false
      rateScore.value = 0
      rateComment.value = ''
      unread.value = 0
      await nextTick(scrollBottom)
    }
  } catch (e) { /* 忽略 */ }
}

const loadUnread = async () => {
  if (open.value) return
  try {
    const r = await supportApi.unread()
    if (r.code === 200) unread.value = r.data.unread
  } catch (e) { /* 忽略 */ }
}

const toggle = () => {
  open.value = !open.value
  if (open.value) load()
}

const send = async () => {
  const content = input.value.trim()
  if (!content || sending.value) return
  sending.value = true
  thinking.value = true
  try {
    const r = await supportApi.send(content)
    if (r.code === 200) {
      messages.value = r.data.messages
      status.value = r.data.status
      statusText.value = r.data.statusText
      input.value = ''
      await nextTick(scrollBottom)
    } else {
      ElMessage.error(r.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || '发送失败')
  } finally {
    thinking.value = false
    sending.value = false
  }
}

const quickSend = (q) => {
  input.value = q
  send()
}

const toHuman = async () => {
  try {
    const r = await supportApi.switchHuman()
    if (r.code === 200) {
      messages.value = r.data.messages
      status.value = r.data.status
      statusText.value = r.data.statusText
      ElMessage.success('已为您转接人工客服')
      await nextTick(scrollBottom)
    } else {
      ElMessage.error(r.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || '转接失败')
  }
}

const scrollBottom = () => {
  if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
}

// 结束本次会话
const closeChat = async () => {
  try {
    const r = await supportApi.close()
    if (r.code === 200) {
      messages.value = r.data.messages
      status.value = r.data.status
      statusText.value = r.data.statusText
      ElMessage.success("会话已结束")
    } else {
      ElMessage.error(r.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || "操作失败")
  }
}

// 提交评分
const submitRate = async () => {
  if (!rateScore.value) return
  try {
    const r = await supportApi.rate(rateScore.value, rateComment.value)
    if (r.code === 200) {
      rating.value = r.data.rating
      ratingComment.value = r.data.ratingComment
      rated.value = true
      ElMessage.success("感谢您的评价")
    } else {
      ElMessage.error(r.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || "评价提交失败")
  }
}

// 暂不评价：本次跳过，不提交评分
const skipRate = () => {
  skipped.value = true
  rateScore.value = 0
  rateComment.value = ''
}

// 暴露给父组件：从通知等位置直接打开客服面板
const openChat = () => {
  open.value = true
  load()
}
defineExpose({ openChat })

// 面板打开时轮询新消息（如人工客服回复）
watch(open, (val) => {
  if (val) {
    timer = setInterval(load, 8000)
  } else {
    clearInterval(timer)
    timer = null
  }
})

onMounted(() => {
  loadUnread()
  unreadTimer = setInterval(loadUnread, 15000)
})
onUnmounted(() => {
  clearInterval(timer)
  clearInterval(unreadTimer)
})
</script>

<style scoped>
.support-widget { position: fixed; right: 26px; bottom: 26px; z-index: 1000; }
.fab-wrap { position: relative; }
.fab-badge { display: inline-flex; }

.fab {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  width: 60px; height: 60px; border-radius: 50%; color: #fff; cursor: pointer;
  background: var(--brand-gradient, linear-gradient(135deg, #0ea77b, #06b6d4));
  box-shadow: 0 10px 24px rgba(14, 167, 123, 0.35); font-size: 12px;
}
.fab .el-icon { font-size: 24px; }

.chat-panel {
  width: 350px; height: 500px; background: #fff; border-radius: 18px;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.18); display: flex; flex-direction: column; overflow: hidden;
}
.chat-head {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 16px; background: var(--brand-gradient, linear-gradient(135deg, #0ea77b, #06b6d4)); color: #fff;
}
.head-left { display: flex; align-items: center; gap: 8px; }
.head-title { font-weight: 600; }
.head-right { display: flex; align-items: center; gap: 10px; }
.close-icon { cursor: pointer; }

.msg-list { flex: 1; padding: 16px; overflow-y: auto; background: #f8faf9; }
.msg-row { display: flex; margin-bottom: 14px; }
.msg-row.right { justify-content: flex-end; }
.msg-bubble { max-width: 75%; padding: 8px 12px; border-radius: 12px; }
.msg-bubble.self { background: var(--brand-gradient, #0ea77b); color: #fff; border-bottom-right-radius: 4px; }
.msg-bubble.admin { background: #fff; border: 1px solid var(--border); border-bottom-left-radius: 4px; }
.msg-bubble.robot { background: #eef2f1; border-bottom-left-radius: 4px; }
.msg-who { font-size: 11px; opacity: 0.75; margin-bottom: 2px; }
.msg-content { font-size: 14px; line-height: 1.6; white-space: pre-wrap; }
.msg-content.typing { color: #8a9593; }
.msg-content.typing::after { content: '…'; animation: dot-blink 1s infinite; }
.msg-time { font-size: 11px; margin-top: 3px; opacity: 0.6; }
.msg-empty { text-align: center; color: var(--text-muted); padding: 30px 0; font-size: 13px; }

.chat-foot { border-top: 1px solid var(--border); padding: 10px 12px; }
.quick { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
.input-row { display: flex; gap: 8px; }

.rate-box { margin: 0 12px 10px; padding: 12px; background: #f8faf9; border-radius: 12px; }
.rate-title { font-size: 14px; font-weight: 600; color: var(--text); margin-bottom: 8px; }
.rate-box .el-input { margin: 8px 0; }
.rate-actions { display: flex; gap: 8px; margin-top: 8px; }
.rate-box .el-button { margin-top: 0; }
.rated { display: flex; flex-direction: column; gap: 6px; }
.rated-comment { font-size: 13px; color: var(--text-sub); }

.chat-pop-enter-active, .chat-pop-leave-active { transition: all 0.22s ease; }
.chat-pop-enter-from, .chat-pop-leave-to { opacity: 0; transform: translateY(12px) scale(0.96); }

@keyframes dot-blink { 0%, 100% { opacity: 0.2; } 50% { opacity: 1; } }
</style>
