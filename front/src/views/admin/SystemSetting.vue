<template>
  <div class="sys-setting">
    <div class="page-header">
      <div><h2>系统设置</h2><p>平台基础信息、价格与通知开关</p></div>
      <el-button type="primary" :loading="saving" @click="save">保存设置</el-button>
    </div>

    <el-row :gutter="18" v-loading="loading">
      <el-col :xs="24" :lg="12">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">基础信息</span></template>
          <el-form label-width="140px" label-position="left">
            <el-form-item label="系统名称">
              <el-input v-model="form.systemName" maxlength="30" />
            </el-form-item>
            <el-form-item label="客服电话">
              <el-input v-model="form.servicePhone" maxlength="20" />
            </el-form-item>
            <el-form-item label="默认电价（元/度）">
              <el-input-number v-model="form.defaultPrice" :min="0.1" :max="5" :step="0.1" :precision="2" style="width: 100%" />
            </el-form-item>
            <el-form-item label="订单超时提醒（分钟）">
              <el-input-number v-model="form.timeoutMinute" :min="5" :max="120" style="width: 100%" />
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">功能开关</span></template>
          <div class="switch-item">
            <div><div class="name">开放用户注册</div><div class="desc">关闭后新用户无法自助注册</div></div>
            <el-switch v-model="form.enableRegister" />
          </div>
          <div class="switch-item">
            <div><div class="name">订单状态通知</div><div class="desc">预约成功、充电结束推送站内提醒</div></div>
            <el-switch v-model="form.orderNotice" />
          </div>
          <div class="switch-item">
            <div><div class="name">故障工单通知</div><div class="desc">用户报修后提醒运维人员</div></div>
            <el-switch v-model="form.faultNotice" />
          </div>
          <div class="switch-item">
            <div><div class="name">余额不足提醒</div><div class="desc">余额低于预付金额时提示充值</div></div>
            <el-switch v-model="form.balanceNotice" />
          </div>
        </el-card>

        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">当前配置生效说明</span></template>
          <div class="note">
            “默认电价”仅在新建桩位、未单独设置单价时作为初始值使用；实际计费仍以桩位单价为准。
            修改系统名称会同步显示在用户端顶部欢迎条。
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
const form = ref({
  systemName: '', servicePhone: '', defaultPrice: 1.2, timeoutMinute: 30,
  enableRegister: true, orderNotice: true, faultNotice: true, balanceNotice: true
})

const load = async () => {
  loading.value = true
  try {
    const res = await adminApi.getSetting()
    if (res.code === 200) form.value = res.data
    else ElMessage.error(res.msg)
  } finally {
    loading.value = false
  }
}

const save = async () => {
  saving.value = true
  try {
    const res = await adminApi.saveSetting(form.value)
    if (res.code === 200) {
      ElMessage.success('设置已保存')
      form.value = res.data
      localStorage.setItem('systemName', res.data.systemName)
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.sys-setting { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }
.switch-item { display: flex; justify-content: space-between; align-items: center; padding: 14px 0; border-bottom: 1px solid var(--border); }
.switch-item:last-child { border-bottom: none; }
.name { font-size: 14px; color: var(--text); font-weight: 600; }
.desc { font-size: 12px; color: var(--text-muted); margin-top: 4px; }
.note { font-size: 13px; color: var(--text-sub); line-height: 1.8; }
</style>
