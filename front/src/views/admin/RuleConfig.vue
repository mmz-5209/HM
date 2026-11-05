<template>
  <div class="rule-config">
    <el-container>
      <el-aside width="200px" class="aside">
        <div class="logo">运营后台</div>
        <el-menu default-active="/admin/rule" router background-color="#304156" text-color="#bfcbd9" active-text-color="#409eff">
          <el-menu-item index="/admin/dashboard">数据看板</el-menu-item>
          <el-menu-item index="/admin/station">站点设备管理</el-menu-item>
          <el-menu-item index="/admin/order">订单管理</el-menu-item>
          <el-menu-item index="/admin/rule">规则配置</el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="header"><span>系统规则配置</span></el-header>
        <el-main class="main">
          <el-card title="预约时间规则">
            <el-form :model="ruleForm" label-width="150px" style="max-width: 500px;">
              <el-form-item label="到达前缓冲时长(分钟)">
                <el-input-number v-model="ruleForm.arriveBuffer" :min="0" :max="60" />
                <span style="margin-left: 10px; color: #909399;">用户可提前入场的时间</span>
              </el-form-item>
              <el-form-item label="到达超时阈值(分钟)">
                <el-input-number v-model="ruleForm.arriveTimeout" :min="1" :max="30" />
                <span style="margin-left: 10px; color: #909399;">超时未到自动取消</span>
              </el-form-item>
              <el-form-item label="离场缓冲时长(分钟)">
                <el-input-number v-model="ruleForm.leaveBuffer" :min="0" :max="30" />
                <span style="margin-left: 10px; color: #909399;">充电结束免费停留时间</span>
              </el-form-item>
              <el-form-item label="最低计费时长(分钟)">
                <el-input-number v-model="ruleForm.minChargeDuration" :min="1" :max="60" />
              </el-form-item>
            </el-form>
          </el-card>

          <el-card title="计费与退费规则" style="margin-top: 20px;">
            <el-form :model="ruleForm" label-width="150px" style="max-width: 500px;">
              <el-form-item label="超时占位费(元/分钟)">
                <el-input-number v-model="ruleForm.overtimeFee" :min="0" :step="0.1" />
              </el-form-item>
              <el-form-item label="开启提前离场退费">
                <el-switch v-model="ruleForm.refundEnable" />
              </el-form-item>
              <el-form-item label="取消违约金比例(%)">
                <el-input-number v-model="ruleForm.cancelPenalty" :min="0" :max="100" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="saveConfig">保存配置</el-button>
                <el-button>重置默认</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { defaultRules } from '../../utils/common'

const ruleForm = ref({
  arriveBuffer: defaultRules.arriveBuffer,
  arriveTimeout: defaultRules.arriveTimeout,
  leaveBuffer: defaultRules.leaveBuffer,
  minChargeDuration: defaultRules.minChargeDuration,
  overtimeFee: defaultRules.overtimeFee,
  refundEnable: true,
  cancelPenalty: 10
})

const saveConfig = () => {
  ElMessage.success('配置保存成功，实时生效')
}
</script>

<style scoped>
.aside { background: #304156; height: 100vh; position: fixed; left: 0; top: 0; }
.logo { height: 60px; line-height: 60px; text-align: center; color: #fff; font-size: 18px; font-weight: bold; background: #2b2f3a; }
.header { background: #fff; display: flex; align-items: center; border-bottom: 1px solid #ebeef5; margin-left: 200px; }
.main { background: #f0f2f5; margin-left: 200px; }
</style>
