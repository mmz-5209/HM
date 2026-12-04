<template>
  <div class="support-page">
    <div class="page-header">
      <div><h2>客服消息</h2><p>用户咨询与人工接待在此回复，新消息会在铃铛提醒</p></div>
    </div>

    <div class="chat-body">
      <!-- 左侧会话列表 -->
      <div class="session-list">
        <div v-if="!sessions.length" class="session-empty">暂无咨询会话</div>
        <div v-for="s in sessions" :key="s.id" class="session-item" :class="{ active: s.id === activeId }"
          @click="selectSession(s.id)">
          <el-avatar :size="40" :src="s.avatar">{{ s.nickname.slice(0, 1) }}</el-avatar>
          <div class="session-info">
            <div class="session-top">
              <span class="session-name">{{ s.nickname }}</span>
              <el-rate v-if="s.rating" :model-value="s.rating" disabled size="small" />
              <span class="session-time">{{ s.lastTime }}</span>
            </div>
            <div class="session-bottom">
              <span class="session-last">{{ s.lastMsg }}</span>
              <el-badge v-if="s.unreadAdmin > 0" :value="s.unreadAdmin" class="session-badge" />
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧聊天窗口 -->
      <div class="chat-panel">
        <template v-if="activeSession">
          <div class="chat-head">
            <span class="chat-name">{{ activeSession.nickname }}</span>
            <span class="chat-phone">{{ activeSession.phone }}</span>
            <el-tag size="small" :type="activeSession.status === 'human' ? 'success' : 'info'">
              {{ activeSession.statusText }}
            </el-tag>
            <div class="head-actions">
              <div v-if="activeSession.rating" class="rate-info">
                <el-rate :model-value="activeSession.rating" disabled size="small" />
                <span v-if="activeSession.ratingComment" class="rate-comment">{{ activeSession.ratingComment }}</span>
              </div>
              <el-button v-if="activeSession.status !== 'closed'" size="small" plain type="danger" @click="closeSession">结束会话</el-button>
            </div>
          </div>

          <div ref="msgBox" class="msg-list">
            <div v-for="m in messages" :key="m.id" class="msg-row" :class="msgAlign(m.sender)">
              <div class="msg-bubble" :class="msgType(m.sender)">
                <div class="msg-content">{{ m.content }}</div>
                <div class="msg-time">{{ m.createTime }}</div>
              </div>
            </div>
            <div v-if="!messages.length" class="session-empty">暂无消息</div>
          </div>

          <div class="chat-input">
            <el-input v-model="input" :disabled="activeSession.status === 'closed'" placeholder="输入回复内容，回车发送" clearable
              @keyup.enter="send" />
            <el-button type="primary" :disabled="activeSession.status === 'closed' || !input.trim()" :loading="sending" @click="send">发送</el-button>
          </div>
        </template>
        <div v-else class="chat-placeholder">
          <el-icon><ChatDotRound /></el-icon>
          <p>选择左侧会话开始回复</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const sessions = ref([])
const activeId = ref(null)
const activeSession = ref(null)
const messages = ref([])
const input = ref('')
const sending = ref(false)
const msgBox = ref(null)
let timer = null

const activeSessionMap = computed(() => sessions.value.find(s => s.id === activeId.value))

const msgAlign = (sender) => (sender === 'admin' ? 'right' : 'left')
const msgType = (sender) => ({ admin: 'self', ai: 'robot' }[sender] || 'other')

const loadSessions = async () => {
  try {
    const r = await adminApi.supportSessions()
    if (r.code === 200) sessions.value = r.data.list
  } catch (e) { /* 忽略 */ }
}

const loadMessages = async () => {
  if (!activeId.value) return
  try {
    const r = await adminApi.supportMessages(activeId.value)
    if (r.code === 200) {
      messages.value = r.data.messages
      await nextTick(scrollToBottom)
    }
  } catch (e) { /* 忽略 */ }
}

const selectSession = async (id) => {
  activeId.value = id
  activeSession.value = sessions.value.find(s => s.id === id) || null
  messages.value = []
  await loadMessages()
  // 选中后同步列表未读数
  await loadSessions()
}

const send = async () => {
  const content = input.value.trim()
  if (!content || !activeId.value) return
  sending.value = true
  try {
    const r = await adminApi.supportReply(activeId.value, content)
    if (r.code === 200) {
      messages.value = r.data.messages
      input.value = ''
      await nextTick(scrollToBottom)
      await loadSessions()
    } else {
      ElMessage.error(r.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || '发送失败')
  } finally {
    sending.value = false
  }
}

const scrollToBottom = () => {
  if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
}

const closeSession = async () => {
  if (!activeId.value) return
  try {
    const r = await adminApi.supportClose(activeId.value)
    if (r.code === 200) {
      messages.value = r.data.messages
      ElMessage.success('会话已结束')
      await loadSessions()
    } else {
      ElMessage.error(r.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

onMounted(() => {
  loadSessions()
  // 轮询：刷新会话未读 + 当前会话新消息
  timer = setInterval(() => {
    loadSessions()
    loadMessages()
  }, 8000)
})
onUnmounted(() => clearInterval(timer))
</script>

<style scoped>
.support-page { padding: 4px; }
.page-header { margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }

.chat-body { display: flex; gap: 18px; height: calc(100vh - 150px); }

.session-list {
  width: 320px; flex-shrink: 0; background: #fff; border-radius: var(--radius-lg);
  padding: 12px; overflow-y: auto; box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.session-item {
  display: flex; gap: 10px; padding: 12px 10px; border-radius: 12px; cursor: pointer; margin-bottom: 6px;
}
.session-item:hover { background: #f5f7f7; }
.session-item.active { background: rgba(14, 167, 123, 0.1); }
.session-info { flex: 1; min-width: 0; }
.session-top { display: flex; justify-content: space-between; align-items: center; }
.session-name { font-weight: 600; color: var(--text); font-size: 14px; }
.session-time { font-size: 12px; color: var(--text-muted); }
.session-bottom { display: flex; justify-content: space-between; align-items: center; margin-top: 4px; }
.session-last { font-size: 13px; color: var(--text-sub); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.session-badge { flex-shrink: 0; }
.session-empty { text-align: center; color: var(--text-muted); padding: 40px 0; font-size: 13px; }

.chat-panel {
  flex: 1; background: #fff; border-radius: var(--radius-lg); display: flex; flex-direction: column;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05); overflow: hidden;
}
.chat-head {
  display: flex; align-items: center; gap: 10px; padding: 16px 20px; border-bottom: 1px solid var(--border);
}
.chat-name { font-weight: 600; color: var(--text); }
.chat-phone { font-size: 13px; color: var(--text-muted); }
.head-actions { margin-left: auto; display: flex; align-items: center; gap: 10px; }
.rate-info { display: flex; align-items: center; gap: 6px; }
.rate-comment { font-size: 12px; color: var(--text-muted); max-width: 180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.msg-list { flex: 1; padding: 20px; overflow-y: auto; background: #f8faf9; }
.msg-row { display: flex; margin-bottom: 16px; }
.msg-row.right { justify-content: flex-end; }
.msg-bubble { max-width: 60%; padding: 10px 14px; border-radius: 14px; }
.msg-bubble.self { background: var(--brand-gradient, #0ea77b); color: #fff; border-bottom-right-radius: 4px; }
.msg-bubble.other { background: #fff; color: var(--text); border-bottom-left-radius: 4px; }
.msg-bubble.robot { background: #eef2f1; color: var(--text-sub); border-bottom-left-radius: 4px; }
.msg-content { font-size: 14px; line-height: 1.6; white-space: pre-wrap; }
.msg-time { font-size: 11px; margin-top: 4px; opacity: 0.7; }

.chat-input { display: flex; gap: 10px; padding: 14px 20px; border-top: 1px solid var(--border); }
.chat-input .el-input { flex: 1; }

.chat-placeholder { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--text-muted); gap: 10px; }
.chat-placeholder .el-icon { font-size: 40px; }
</style>
