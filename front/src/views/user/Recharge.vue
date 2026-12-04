<template>
  <div class="recharge-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>充值记录</h2>
          <p>共 {{ count }} 笔充值，累计充值 ￥{{ totalRecharge }}</p>
        </div>
      </div>
      <el-button @click="load">刷新</el-button>
    </div>

    <!-- 余额概览 -->
    <el-row :gutter="18" class="summary">
      <el-col :xs="24" :sm="8">
        <div class="sum-card">
          <div class="sum-label">当前余额（元）</div>
          <div class="sum-val green">￥{{ balance }}</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card">
          <div class="sum-label">累计充值（元）</div>
          <div class="sum-val">￥{{ totalRecharge }}</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="sum-card">
          <div class="sum-label">充值笔数</div>
          <div class="sum-val">{{ count }}</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="18">
      <!-- 充值操作 -->
      <el-col :xs="24" :lg="10">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">账户充值</span></template>
          <div class="amount-grid">
            <div v-for="a in amounts" :key="a" class="amount-item"
              :class="{ active: form.amount === a }" @click="form.amount = a">
              <div class="amount-val">￥{{ a }}</div>
            </div>
          </div>

          <el-input-number v-model="form.amount" :min="1" :max="5000" :step="10"
            style="width: 100%; margin: 14px 0" />

          <el-radio-group v-model="form.payType" style="margin-bottom: 14px">
            <el-radio-button value="微信支付">微信支付</el-radio-button>
            <el-radio-button value="支付宝">支付宝</el-radio-button>
          </el-radio-group>

          <el-button type="primary" size="large" style="width: 100%" :loading="recharging" @click="doRecharge">
            确认充值 ￥{{ form.amount }}
          </el-button>
        </el-card>
      </el-col>

      <!-- 充值流水 -->
      <el-col :xs="24" :lg="14">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">充值流水</span></template>
          <el-table :data="records" v-loading="loading" style="width: 100%">
            <el-table-column prop="createTime" label="充值时间" width="180" />
            <el-table-column prop="payType" label="支付方式" width="110" />
            <el-table-column label="充值金额" width="120">
              <template #default="{ row }"><span class="money">+￥{{ row.amount }}</span></template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 'ok' ? 'success' : 'danger'">
                  {{ row.status === 'ok' ? '成功' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
            <template #empty><el-empty description="还没有充值记录" :image-size="70" /></template>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { userApi } from '../../api'

const router = useRouter()
const route = useRoute()
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const recharging = ref(false)
const balance = ref('0.00')
const totalRecharge = ref('0.00')
const count = ref(0)
const records = ref([])
const amounts = [50, 100, 200, 500]
const form = ref({ amount: 100, payType: '微信支付' })

const load = async () => {
  loading.value = true
  try {
    const res = await userApi.recharges()
    if (res.code === 200) {
      balance.value = res.data.balance
      totalRecharge.value = res.data.totalRecharge
      count.value = res.data.count
      records.value = res.data.records || []
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}

const doRecharge = async () => {
  if (!form.value.amount || form.value.amount < 1) {
    return ElMessage.error('充值金额至少 1 元')
  }
  recharging.value = true
  try {
    const res = await userApi.recharge(form.value.amount, form.value.payType)
    if (res.code === 200) {
      ElMessage.success(`充值成功，当前余额 ￥${res.data.balance}`)
      await load()
    } else {
      ElMessage.error(res.msg)
    }
  } catch (e) {
    ElMessage.error(e.message || '充值失败')
  } finally {
    recharging.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.recharge-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }

.summary { margin-bottom: 4px; }
.sum-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 18px 22px; margin-bottom: 18px; box-shadow: var(--shadow-soft); }
.sum-label { font-size: 13px; color: var(--text-muted); }
.sum-val { font-size: 26px; font-weight: 700; color: var(--text); margin-top: 6px; }
.sum-val.green { color: #67c23a; }

.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }

.amount-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.amount-item {
  border: 1px solid var(--border); border-radius: var(--radius-md); padding: 14px 0;
  text-align: center; cursor: pointer; transition: all 0.2s; background: #f8fafc;
}
.amount-item.active { border-color: #0ea77b; background: rgba(14, 167, 123, 0.1); }
.amount-val { font-size: 16px; font-weight: 700; color: var(--text); }

.money { color: #67c23a; font-weight: 600; }
</style>
