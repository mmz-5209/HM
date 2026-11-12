<template>
  <div class="profile-page" v-loading="loading">
    <div class="page-header">
      <h2>个人中心</h2>
      <p>管理你的账号资料、安全设置与钱包</p>
    </div>

    <!-- 顶部账号卡 -->
    <div class="user-banner">
      <el-avatar :size="72" class="avatar">{{ (user.nickname || 'U').slice(0, 1) }}</el-avatar>
      <div class="banner-info">
        <div class="banner-name">{{ user.nickname || '充电用户' }}</div>
        <div class="banner-sub">{{ maskPhone(user.phone) }} · 注册于 {{ (user.createTime || '').slice(0, 10) }}</div>
      </div>
      <div class="banner-wallet">
        <div class="wallet-item">
          <div class="wallet-label">账户余额</div>
          <div class="wallet-val">￥{{ user.balance ?? '0.00' }}</div>
        </div>
        <div class="wallet-item">
          <div class="wallet-label">碳积分</div>
          <div class="wallet-val green">{{ user.carbonPoints ?? 0 }}</div>
        </div>
      </div>
    </div>

    <el-row :gutter="18">
      <!-- 账号信息 -->
      <el-col :xs="24" :lg="12">
        <el-card class="panel" shadow="never">
          <template #header>
            <div class="panel-head">
              <span class="panel-title">账号信息</span>
              <el-link type="primary" :underline="false" @click="editing = !editing">
                {{ editing ? '取消编辑' : '编辑资料' }}
              </el-link>
            </div>
          </template>

          <el-form :model="form" label-width="90px" v-if="editing">
            <el-form-item label="昵称">
              <el-input v-model="form.nickname" placeholder="请输入昵称" maxlength="20" />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="form.phone" maxlength="11" placeholder="请输入手机号" />
            </el-form-item>
            <el-form-item label="用户名">
              <el-input v-model="user.username" disabled placeholder="未设置" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveProfile">保存资料</el-button>
            </el-form-item>
          </el-form>

          <el-descriptions v-else :column="1" size="large" border>
            <el-descriptions-item label="用户名">{{ user.username || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="昵称">{{ user.nickname || '充电用户' }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ user.phone }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ user.createTime }}</el-descriptions-item>
            <el-descriptions-item label="账号状态">
              <el-tag size="small" :type="user.status === 1 ? 'success' : 'danger'">
                {{ user.status === 1 ? '正常' : '已禁用' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 安全设置 -->
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">安全设置</span></template>
          <div class="set-item">
            <div>
              <div class="set-name">登录手机号</div>
              <div class="set-desc">当前绑定 {{ maskPhone(user.phone) }}，用于短信验证码登录</div>
            </div>
            <el-button size="small" @click="editing = true">修改</el-button>
          </div>
          <div class="set-item">
            <div>
              <div class="set-name">登录密码</div>
              <div class="set-desc">建议定期更换密码，保护账户余额安全</div>
            </div>
            <el-button size="small" @click="resetDialog = true">重置</el-button>
          </div>
          <div class="set-item">
            <div>
              <div class="set-name">退出登录</div>
              <div class="set-desc">退出后需要重新登录才能预约充电</div>
            </div>
            <el-button size="small" type="danger" plain @click="logout">退出</el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 充值与积分 -->
      <el-col :xs="24" :lg="12">
        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">账户充值</span></template>

          <div class="amount-grid">
            <div v-for="a in amounts" :key="a" class="amount-item"
              :class="{ active: rechargeForm.amount === a }" @click="rechargeForm.amount = a">
              <div class="amount-val">￥{{ a }}</div>
            </div>
          </div>

          <el-input-number v-model="rechargeForm.amount" :min="1" :max="5000" :step="10"
            style="width: 100%; margin: 14px 0" />

          <el-radio-group v-model="rechargeForm.payType" style="margin-bottom: 14px">
            <el-radio-button value="微信支付">微信支付</el-radio-button>
            <el-radio-button value="支付宝">支付宝</el-radio-button>
          </el-radio-group>

          <el-button type="primary" size="large" style="width: 100%" :loading="recharging" @click="doRecharge">
            确认充值 ￥{{ rechargeForm.amount }}
          </el-button>
        </el-card>

        <el-card class="panel" shadow="never">
          <template #header><span class="panel-title">积分与兑换</span></template>
          <div class="points-box">
            <div class="points-num">{{ user.carbonPoints ?? 0 }}</div>
            <div class="points-label">碳积分余额</div>
          </div>
          <el-divider />
          <div class="exchange-list">
            <div class="exchange-item">
              <span>100 积分抵扣 ￥5 充电费</span>
              <el-button size="small" disabled>敬请期待</el-button>
            </div>
            <div class="exchange-item">
              <span>300 积分兑换 1 次免预约手续费</span>
              <el-button size="small" disabled>敬请期待</el-button>
            </div>
          </div>
          <div class="tip">每完成一次充电可获得 10 碳积分，积分规则由运营后台统一配置。</div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="resetDialog" title="重置登录密码" width="420px">
      <el-alert type="info" :closable="false" show-icon
        title="演示环境暂未开放自助改密，请联系管理员在后台重置" />
      <template #footer><el-button type="primary" @click="resetDialog = false">知道了</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { userApi } from '../../api'

const router = useRouter()
const loading = ref(false)
const saving = ref(false)
const recharging = ref(false)
const editing = ref(false)
const resetDialog = ref(false)
const user = ref({})
const form = ref({ nickname: '', phone: '' })
const amounts = [50, 100, 200, 500]
const rechargeForm = ref({ amount: 100, payType: '微信支付' })

const maskPhone = (p) => (p ? p.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2') : '-')

const load = async () => {
  loading.value = true
  try {
    const res = await userApi.info()
    if (res.code === 200) {
      user.value = res.data
      form.value.nickname = res.data.nickname
      form.value.phone = res.data.phone
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    loading.value = false
  }
}

const saveProfile = async () => {
  if (!/^1[3-9]\d{9}$/.test(form.value.phone)) return ElMessage.error('请输入正确的手机号')
  saving.value = true
  try {
    const res = await userApi.updateInfo({ nickname: form.value.nickname, phone: form.value.phone })
    if (res.code === 200) {
      ElMessage.success('资料已更新')
      editing.value = false
      localStorage.setItem('userPhone', form.value.phone)
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    saving.value = false
  }
}

const doRecharge = async () => {
  if (!rechargeForm.value.amount || rechargeForm.value.amount < 1) {
    return ElMessage.error('充值金额至少 1 元')
  }
  recharging.value = true
  try {
    const res = await userApi.recharge(rechargeForm.value.amount, rechargeForm.value.payType)
    if (res.code === 200) {
      ElMessage.success(`充值成功，当前余额 ￥${res.data.balance}`)
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    recharging.value = false
  }
}

const logout = () => {
  localStorage.removeItem('userPhone')
  localStorage.removeItem('userName')
  ElMessage.success('已退出登录')
  router.push('/login')
}

onMounted(load)
</script>

<style scoped>
.profile-page { padding: 4px; }
.page-header { margin-bottom: 18px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: #303133; }
.page-header p { margin: 0; font-size: 13px; color: #909399; }

.user-banner {
  display: flex; align-items: center; gap: 20px;
  background: linear-gradient(135deg, #409eff, #66b1ff);
  border-radius: 14px; padding: 22px 26px; color: #fff; margin-bottom: 18px;
}
.avatar { background: rgba(255, 255, 255, 0.25); font-size: 26px; }
.banner-info { flex: 1; }
.banner-name { font-size: 20px; font-weight: 600; }
.banner-sub { font-size: 13px; opacity: 0.85; margin-top: 6px; }
.banner-wallet { display: flex; gap: 40px; }
.wallet-label { font-size: 12px; opacity: 0.85; }
.wallet-val { font-size: 24px; font-weight: 700; }
.wallet-val.green { color: #d4ffd9; }

.panel { border-radius: 12px; margin-bottom: 18px; }
.panel-head { display: flex; justify-content: space-between; align-items: center; }
.panel-title { font-size: 16px; font-weight: 600; color: #303133; }

.set-item { display: flex; justify-content: space-between; align-items: center; padding: 14px 0; border-bottom: 1px solid #f2f3f5; }
.set-item:last-child { border-bottom: none; }
.set-name { font-size: 14px; color: #303133; font-weight: 600; }
.set-desc { font-size: 12px; color: #909399; margin-top: 4px; }

.amount-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.amount-item {
  border: 1px solid #dcdfe6; border-radius: 8px; padding: 14px 0; text-align: center;
  cursor: pointer; transition: all 0.2s;
}
.amount-item.active { border-color: #409eff; background: #ecf5ff; color: #409eff; }
.amount-val { font-size: 16px; font-weight: 600; }

.points-box { text-align: center; padding: 10px 0 4px; }
.points-num { font-size: 32px; font-weight: 700; color: #23b26d; }
.points-label { font-size: 13px; color: #909399; }
.exchange-item { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; font-size: 14px; color: #606266; }
.tip { font-size: 12px; color: #909399; margin-top: 10px; }
</style>
