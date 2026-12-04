<template>
  <div class="points-page" v-loading="loading">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>碳积分兑换</h2>
          <p>充电完成可累计碳积分，积分可兑换充电抵扣券与手续费券</p>
        </div>
      </div>
    </div>

    <!-- 积分概览 -->
    <div class="points-overview">
      <div class="overview-item">
        <div class="overview-label">当前碳积分</div>
        <div class="overview-val green">{{ points.carbonPoints ?? 0 }}</div>
      </div>
      <div class="overview-divider"></div>
      <div class="overview-item">
        <div class="overview-label">账户余额（元）</div>
        <div class="overview-val">￥{{ points.balance ?? '0.00' }}</div>
      </div>
    </div>

    <!-- 可兑换商品 -->
    <el-row :gutter="18">
      <el-col :xs="24" :sm="12" :md="8" v-for="item in items" :key="item.code">
        <el-card class="gift-card" shadow="hover">
          <div class="gift-icon">
            <el-icon><Present /></el-icon>
          </div>
          <div class="gift-name">{{ item.name }}</div>
          <div class="gift-desc">{{ item.desc }}</div>
          <div class="gift-foot">
            <span class="gift-cost">{{ item.cost }} 积分</span>
            <el-button size="small" type="primary" :disabled="!item.enough"
              :loading="exchanging === item.code" @click="onExchange(item)">
              {{ item.enough ? '兑换' : '积分不足' }}
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 兑换记录 -->
    <el-card class="panel" shadow="never">
      <template #header><span class="panel-title">兑换记录</span></template>
      <el-empty v-if="!records.length" description="还没有兑换记录" :image-size="70" />
      <div v-for="r in records" :key="r.id" class="record-item">
        <div class="record-main">
          <div class="record-name">{{ r.itemName }}</div>
          <div class="record-time">{{ r.createTime }}</div>
        </div>
        <div class="record-right">
          <span class="record-cost">-{{ r.costPoints }} 积分</span>
          <el-tag size="small" effect="plain" :type="r.rewardType === 'balance' ? 'success' : 'warning'">
            得 {{ r.rewardValue }}
          </el-tag>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Present } from '@element-plus/icons-vue'
import { userApi } from '../../api'

const route = useRoute()
const router = useRouter()
// 仅从个人中心等内容页进入时显示返回按钮；侧边栏直接进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => { if (window.history.length > 1) router.back(); else router.push('/profile') }

const loading = ref(false)
const exchanging = ref('')
const points = ref({ carbonPoints: 0, balance: 0 })
const items = ref([])
const records = ref([])

const load = async () => {
  loading.value = true
  try {
    const res = await userApi.points()
    if (res.code === 200) {
      points.value = { carbonPoints: res.data.carbonPoints, balance: res.data.balance }
      items.value = res.data.items || []
      records.value = res.data.records || []
    }
  } finally {
    loading.value = false
  }
}

const onExchange = async (item) => {
  try {
    await ElMessageBox.confirm(`确认用 ${item.cost} 积分兑换「${item.name}」吗？`, '兑换确认', {
      confirmButtonText: '确认兑换',
      cancelButtonText: '取消',
      type: 'warning'
    })
  } catch (e) {
    return
  }
  exchanging.value = item.code
  try {
    const res = await userApi.exchange(item.code)
    if (res.code === 200) {
      ElMessage.success(res.msg || '兑换成功')
      await load()
    } else {
      ElMessage.error(res.msg || '兑换失败')
    }
  } catch (e) {
    ElMessage.error(e.message || '兑换失败')
  } finally {
    exchanging.value = ''
  }
}

onMounted(load)
</script>

<style scoped>
.points-page { padding: 4px; }
.page-header { margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }

.points-overview {
  display: flex; align-items: center; gap: 32px;
  background: linear-gradient(135deg, #0b3d33 0%, #0d9469 60%, #0891b2 100%);
  border-radius: var(--radius-lg); padding: 24px 28px; color: #fff; margin-bottom: 18px;
  box-shadow: 0 14px 30px rgba(11, 61, 51, 0.26);
}
.overview-item { flex: 1; }
.overview-label { font-size: 13px; opacity: 0.85; }
.overview-val { font-size: 30px; font-weight: 700; margin-top: 6px; }
.overview-val.green { color: #d4ffd9; }
.overview-divider { width: 1px; align-self: stretch; background: rgba(255, 255, 255, 0.18); }

.gift-card { border-radius: var(--radius-lg); margin-bottom: 18px; text-align: center; }
.gift-icon {
  width: 52px; height: 52px; border-radius: 14px; margin: 0 auto 12px;
  display: flex; align-items: center; justify-content: center;
  background: #e8f7f2; color: #0ea77b; font-size: 26px;
}
.gift-name { font-size: 16px; font-weight: 600; color: var(--text); }
.gift-desc { font-size: 12px; color: var(--text-muted); margin: 6px 0 14px; }
.gift-foot { display: flex; justify-content: space-between; align-items: center; }
.gift-cost { font-size: 15px; font-weight: 700; color: #0ea77b; }

.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }
.record-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 13px 0; border-bottom: 1px solid var(--border);
}
.record-item:last-child { border-bottom: none; }
.record-name { font-size: 14px; color: var(--text); font-weight: 600; }
.record-time { font-size: 12px; color: var(--text-muted); margin-top: 4px; }
.record-right { display: flex; align-items: center; gap: 12px; }
.record-cost { font-size: 14px; color: #f56c6c; font-weight: 600; }
</style>
