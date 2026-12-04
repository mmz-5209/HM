<template>
  <div class="rule-config">
    <div class="page-header">
      <div><h2>规则配置</h2><p>预约、超时、计费与退款规则，保存后即时生效</p></div>
      <div class="tools">
        <el-button @click="resetDefault">恢复默认</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存规则</el-button>
      </div>
    </div>

    <el-row :gutter="18" v-loading="loading">
      <el-col :xs="24" :lg="12">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">预约与到站规则</span></template>
          <el-form label-width="180px" label-position="left">
            <el-form-item label="可提前核销时间（分钟）">
              <el-input-number v-model="form.arriveBuffer" :min="0" :max="120" style="width: 100%" />
            </el-form-item>
            <el-form-item label="超时未到取消时限（分钟）">
              <el-input-number v-model="form.arriveTimeout" :min="1" :max="120" style="width: 100%" />
            </el-form-item>
            <el-form-item label="离场缓冲时间（分钟）">
              <el-input-number v-model="form.leaveBuffer" :min="0" :max="120" style="width: 100%" />
            </el-form-item>
            <el-form-item label="最低计费时长（分钟）">
              <el-input-number v-model="form.minChargeDuration" :min="1" :max="120" style="width: 100%" />
            </el-form-item>
          </el-form>
          <div class="hint">
            例：可提前核销 15 分钟表示到达时间前 15 分钟即可凭密码开桩；超时 10 分钟未到站将自动取消订单。
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">计费与退款规则</span></template>
          <el-form label-width="180px" label-position="left">
            <el-form-item label="超时占位费（元/分钟）">
              <el-input-number v-model="form.overtimeFee" :min="0" :max="20" :step="0.1" :precision="2" style="width: 100%" />
            </el-form-item>
            <el-form-item label="取消预约违约金（%）">
              <el-input-number v-model="form.cancelPenalty" :min="0" :max="100" style="width: 100%" />
            </el-form-item>
            <el-form-item label="开启未消费退还">
              <el-switch v-model="form.refundEnable" />
            </el-form-item>
          </el-form>
          <div class="hint">
            充电结束按实际时长结算：实际费用 = 功率 × 实际时长 × 站点单价，多付部分退回账户余额。
          </div>
        </el-card>

        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">规则预览</span></template>
          <div class="preview">
            <div>到达前 <b>{{ form.arriveBuffer }}</b> 分钟可核销 · 超时 <b>{{ form.arriveTimeout }}</b> 分钟自动取消</div>
            <div>最低计费 <b>{{ form.minChargeDuration }}</b> 分钟 · 占位费 <b>￥{{ form.overtimeFee }}</b>/分钟</div>
            <div>取消扣款 <b>{{ form.cancelPenalty }}%</b> · 未消费退款 <b>{{ form.refundEnable ? '开启' : '关闭' }}</b></div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const loading = ref(false)
const saving = ref(false)
const form = ref({ arriveBuffer: 15, arriveTimeout: 10, leaveBuffer: 10, minChargeDuration: 15, overtimeFee: 0.5, cancelPenalty: 10, refundEnable: true })

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.getRule()
    if (res.code === 200) form.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const save = async () => {
  saving.value = true
  try {
    const res = await adminApi.saveRule(form.value)
    if (res.code === 200) {
      ElMessage.success('规则已保存并生效')
      form.value = res.data
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    saving.value = false
  }
}

const resetDefault = () => {
  form.value = { arriveBuffer: 15, arriveTimeout: 10, leaveBuffer: 10, minChargeDuration: 15, overtimeFee: 0.5, cancelPenalty: 10, refundEnable: true }
  ElMessage.info('已填入默认值，点击“保存规则”后生效')
}

onMounted(load)
</script>

<style scoped>
.rule-config { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.tools { display: flex; gap: 10px; }
.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }
.hint { font-size: 12px; color: var(--text-muted); line-height: 1.7; background: #f7f9fc; border-radius: 8px; padding: 10px 12px; }
.preview div { font-size: 14px; color: var(--text-sub); padding: 6px 0; }
.preview b { color: #0ea77b; }
</style>
