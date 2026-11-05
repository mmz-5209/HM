<template>
  <div class="reserve-page">
    <el-page-header @back="$router.back()" content="预约充电" />

    <el-card class="station-card" v-if="station">
      <h3>{{ station.name }}</h3>
      <p>地址：{{ station.address }}</p>
      <p>单价：{{ station.price }}元/度 · {{ station.type }}</p>
    </el-card>

    <el-card class="form-card">
      <h4>预约信息</h4>
      <el-form :model="form" label-width="120px">
        <el-form-item label="预计到达时间">
          <el-date-picker
            v-model="form.arriveTime"
            type="datetime"
            placeholder="选择到达时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
          />
          <div class="tip">💡 可提前{{ rules.arriveBuffer }}分钟入场，超时{{ rules.arriveTimeout }}分钟自动取消</div>
        </el-form-item>

        <el-form-item label="预计充电时长">
          <el-select v-model="form.duration" placeholder="选择充电时长" style="width: 100%">
            <el-option label="30分钟" :value="0.5" />
            <el-option label="1小时" :value="1" />
            <el-option label="1.5小时" :value="1.5" />
            <el-option label="2小时" :value="2" />
          </el-select>
        </el-form-item>

        <el-form-item label="预计离开时间">
          <span>{{ expectLeaveTime || '请选择时间' }}</span>
          <div class="tip">💡 充电结束后有{{ rules.leaveBuffer }}分钟免费离场缓冲</div>
        </el-form-item>

        <el-form-item label="预估费用">
          <span class="price">￥{{ totalFee }}</span>
          <div class="tip">💡 提前结束按实际时长计费，未使用费用自动退回</div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" style="width: 100%" size="large" @click="submitReserve">
            确认预约并支付
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { mockData } from '../../utils/request'
import { defaultRules, calcLeaveTime, formatTime, generatePassword } from '../../utils/common'

const route = useRoute()
const router = useRouter()
const rules = ref(defaultRules)
const station = ref(mockData.stations.find(s => s.id == route.params.stationId))

const form = ref({
  arriveTime: '',
  duration: 1
})

// 计算预计离开时间
const expectLeaveTime = computed(() => {
  if (!form.value.arriveTime || !form.value.duration) return ''
  const leaveTime = calcLeaveTime(form.value.arriveTime, form.value.duration)
  return formatTime(leaveTime)
})

// 计算预估费用
const totalFee = computed(() => {
  if (!form.value.duration) return '0.00'
  return (station.value.price * form.value.duration * 60 * 0.1).toFixed(2)
})

// 提交预约
const submitReserve = () => {
  if (!form.value.arriveTime || !form.value.duration) {
    ElMessage.error('请完善预约信息')
    return
  }

  // 模拟生成订单
  const newOrder = {
    id: 'ORD' + Date.now(),
    stationName: station.value.name,
    pileNo: 'A' + Math.floor(Math.random()*10),
    password: generatePassword(),
    expectArriveTime: form.value.arriveTime,
    expectLeaveTime: expectLeaveTime.value,
    prePayAmount: Number(totalFee.value),
    actualChargeFee: 0,
    refundAmount: 0,
    status: 0,
    endType: 0
  }

  mockData.orders.unshift(newOrder)
  ElMessage.success('预约成功！预约密码已发送')
  router.push(`/order/${newOrder.id}`)
}
</script>

<style scoped>
.reserve-page {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}
.station-card, .form-card {
  margin-top: 20px;
}
.tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}
.price {
  font-size: 24px;
  color: #f56c6c;
  font-weight: bold;
}
</style>
