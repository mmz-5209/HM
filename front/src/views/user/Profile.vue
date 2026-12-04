<template>
  <div class="profile-page" v-loading="loading">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>个人中心</h2>
          <p>管理你的账号资料、安全设置与钱包</p>
        </div>
      </div>
    </div>

    <!-- 顶部账号卡 -->
    <div class="user-banner">
      <el-avatar :size="72" class="avatar" :src="user.avatar" @click="pickAvatar">{{ (user.nickname || 'U').slice(0, 1) }}</el-avatar>
      <input ref="avatarInput" type="file" accept="image/*" hidden @change="onAvatarChange" />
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
          <el-link type="primary" :underline="false" class="wallet-link" @click="goPoints">去兑换</el-link>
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
            <el-form-item label="头像">
              <div class="form-avatar" @click="pickAvatar">
                <el-avatar :size="56" :src="user.avatar">{{ (user.nickname || 'U').slice(0, 1) }}</el-avatar>
                <span class="avatar-tip">点击更换</span>
              </div>
            </el-form-item>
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
            <el-button size="small" @click="openPhoneDialog">修改</el-button>
          </div>
          <div class="set-item">
            <div>
              <div class="set-name">登录密码</div>
              <div class="set-desc">建议定期更换密码，保护账户余额安全</div>
            </div>
            <el-button size="small" @click="pwdDialog = true">重置</el-button>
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
          <div class="points-box" @click="goPoints">
            <div class="points-num">{{ user.carbonPoints ?? 0 }}</div>
            <div class="points-label">碳积分余额，点击去兑换</div>
          </div>
          <el-divider />
          <div class="exchange-list">
            <div class="exchange-item">
              <span>积分可兑换充电抵扣券、免预约手续费券</span>
              <el-button size="small" type="primary" @click="goPoints">前往兑换</el-button>
            </div>
          </div>
          <div class="tip">每完成一次充电可获得 10 碳积分，积分规则由运营后台统一配置。</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 更换手机号弹窗 -->
    <el-dialog v-model="phoneDialog" title="更换登录手机号" width="420px">
      <el-form :model="phoneForm" label-width="90px">
        <el-form-item label="新手机号">
          <el-input v-model="phoneForm.phone" maxlength="11" placeholder="请输入新手机号" />
        </el-form-item>
        <el-form-item label="验证码">
          <div style="display: flex; gap: 10px; width: 100%">
            <el-input v-model="phoneForm.code" maxlength="6" placeholder="6 位验证码" />
            <el-button :disabled="codeCountdown > 0" @click="sendPhoneCode">
              {{ codeCountdown > 0 ? `${codeCountdown}s` : '获取验证码' }}
            </el-button>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="phoneDialog = false">取消</el-button>
        <el-button type="primary" :loading="phoneSaving" @click="submitPhone">确认更换</el-button>
      </template>
    </el-dialog>

    <!-- 重置密码弹窗 -->
    <el-dialog v-model="pwdDialog" title="重置登录密码" width="420px">
      <el-form :model="pwdForm" label-width="90px">
        <el-form-item label="原密码">
          <el-input v-model="pwdForm.oldPassword" type="password" show-password
            placeholder="未设置过密码可留空" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="pwdForm.newPassword" type="password" show-password placeholder="至少 6 位" />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="pwdForm.confirm" type="password" show-password placeholder="再次输入新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pwdDialog = false">取消</el-button>
        <el-button type="primary" :loading="pwdSaving" @click="submitPwd">确认重置</el-button>
      </template>
    </el-dialog>

    <!-- 头像裁剪弹窗 -->
    <AvatarCropper v-model="cropperVisible" :image-url="cropperImage" @confirm="onCropperConfirm" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { userApi } from '../../api'
import AvatarCropper from '../../components/AvatarCropper.vue'
import { setAvatar } from '../../store/user'

const router = useRouter()
const route = useRoute()
// 仅从首页统计卡进入时显示返回按钮；侧边栏/头像下拉进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')
const goPoints = () => router.push('/points?from=home')
const loading = ref(false)
const saving = ref(false)
const recharging = ref(false)
const editing = ref(false)
const user = ref({})
const form = ref({ nickname: '', phone: '' })

// 更换手机号弹窗
const phoneDialog = ref(false)
const phoneSaving = ref(false)
const codeCountdown = ref(0)
const phoneForm = ref({ phone: '', code: '' })
let codeTimer = null

// 重置密码弹窗
const pwdDialog = ref(false)
const pwdSaving = ref(false)
const pwdForm = ref({ oldPassword: '', newPassword: '', confirm: '' })
const amounts = [50, 100, 200, 500]
const rechargeForm = ref({ amount: 100, payType: '微信支付' })

const maskPhone = (p) => (p ? p.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2') : '-')

// 更换头像：选图 → 裁剪弹窗 → 上传
const avatarInput = ref(null)
const cropperVisible = ref(false)
const cropperImage = ref('')
const pickAvatar = () => {
  if (avatarInput.value) avatarInput.value.click()
}
const onAvatarChange = (e) => {
  const file = e.target.files && e.target.files[0]
  e.target.value = ''
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    cropperImage.value = reader.result
    cropperVisible.value = true
  }
  reader.onerror = () => ElMessage.error('图片读取失败，请换一张试试')
  reader.readAsDataURL(file)
}
const onCropperConfirm = async (blob) => {
  try {
    const res = await userApi.uploadAvatar(blob)
    if (res.code === 200) {
      user.value.avatar = res.data.avatar
      setAvatar(res.data.avatar)
      ElMessage.success('头像已更新')
      cropperVisible.value = false
    } else {
      ElMessage.error(res.msg || '头像上传失败')
    }
  } catch (err) {
    ElMessage.error(err.message || '头像上传失败')
  }
}

const load = async () => {
  loading.value = true
  try {
    const res = await userApi.info()
    if (res.code === 200) {
      user.value = res.data
      form.value.nickname = res.data.nickname
      form.value.phone = res.data.phone
      setAvatar(res.data.avatar || '')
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

const openPhoneDialog = () => {
  phoneForm.value = { phone: '', code: '' }
  phoneDialog.value = true
}

const sendPhoneCode = async () => {
  if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone)) {
    return ElMessage.error('请先输入正确的新手机号')
  }
  const res = await userApi.sendCode(phoneForm.value.phone)
  if (res.code === 200) {
    ElMessage.success('验证码已发送（测试码 123456）')
    codeCountdown.value = 60
    codeTimer = setInterval(() => {
      codeCountdown.value--
      if (codeCountdown.value <= 0) {
        clearInterval(codeTimer)
        codeTimer = null
      }
    }, 1000)
  } else {
    ElMessage.error(res.msg)
  }
}

const submitPhone = async () => {
  if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone)) return ElMessage.error('请输入正确的手机号')
  if (!phoneForm.value.code) return ElMessage.error('请输入验证码')
  phoneSaving.value = true
  try {
    const res = await userApi.changePhone({ phone: phoneForm.value.phone, code: phoneForm.value.code })
    if (res.code === 200) {
      ElMessage.success('手机号已更换')
      localStorage.setItem('userPhone', phoneForm.value.phone)
      phoneDialog.value = false
      load()
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    phoneSaving.value = false
  }
}

const submitPwd = async () => {
  if (!pwdForm.value.newPassword) return ElMessage.error('请输入新密码')
  if (pwdForm.value.newPassword.length < 6) return ElMessage.error('新密码长度至少 6 位')
  if (pwdForm.value.newPassword !== pwdForm.value.confirm) return ElMessage.error('两次输入的新密码不一致')
  pwdSaving.value = true
  try {
    const res = await userApi.changePassword({
      oldPassword: pwdForm.value.oldPassword,
      newPassword: pwdForm.value.newPassword
    })
    if (res.code === 200) {
      ElMessage.success('密码已重置')
      pwdDialog.value = false
      pwdForm.value = { oldPassword: '', newPassword: '', confirm: '' }
    } else {
      ElMessage.error(res.msg)
    }
  } finally {
    pwdSaving.value = false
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
  setAvatar('')
  ElMessage.success('已退出登录')
  router.push('/login')
}

onMounted(load)
onBeforeUnmount(() => {
  if (codeTimer) { clearInterval(codeTimer); codeTimer = null }
})
</script>

<style scoped>
.profile-page { padding: 4px; }
.page-header { margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }

.user-banner {
  position: relative;
  display: flex; align-items: center; gap: 20px;
  background: linear-gradient(135deg, #0b3d33 0%, #0d9469 60%, #0891b2 100%);
  border-radius: var(--radius-lg); padding: 24px 28px; color: #fff; margin-bottom: 18px;
  box-shadow: 0 14px 30px rgba(11, 61, 51, 0.26);
  overflow: hidden;
}
.user-banner::after {
  content: '';
  position: absolute; right: 30px; top: -50px;
  width: 160px; height: 160px; border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
}
.avatar { position: relative; z-index: 1; background: rgba(255, 255, 255, 0.25); font-size: 26px; cursor: pointer; }
.form-avatar { display: flex; align-items: center; gap: 12px; cursor: pointer; }
.form-avatar:hover .avatar-tip { color: var(--brand-1); }
.avatar-tip { font-size: 13px; color: var(--text-muted); }
.banner-info { position: relative; z-index: 1; flex: 1; }
.banner-name { font-size: 20px; font-weight: 600; }
.banner-sub { font-size: 13px; opacity: 0.85; margin-top: 6px; }
.banner-wallet { position: relative; z-index: 1; display: flex; gap: 40px; }
.wallet-item { position: relative; }
.wallet-label { font-size: 12px; opacity: 0.85; }
.wallet-val { font-size: 24px; font-weight: 700; }
.wallet-val.green { color: #d4ffd9; }
.wallet-link { font-size: 12px; margin-top: 4px; }
.points-box { cursor: pointer; }

.panel { border-radius: var(--radius-lg); margin-bottom: 18px; }
.panel-head { display: flex; justify-content: space-between; align-items: center; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); }

.set-item { display: flex; justify-content: space-between; align-items: center; padding: 14px 0; border-bottom: 1px solid var(--border); }
.set-item:last-child { border-bottom: none; }
.set-name { font-size: 14px; color: var(--text); font-weight: 600; }
.set-desc { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

.amount-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.amount-item {
  border: 1px solid var(--border-strong); border-radius: 8px; padding: 14px 0; text-align: center;
  cursor: pointer; transition: all 0.2s;
}
.amount-item.active { border-color: #0ea77b; background: #e8f7f2; color: #0ea77b; }
.amount-val { font-size: 16px; font-weight: 600; }

.points-box { text-align: center; padding: 10px 0 4px; }
.points-num { font-size: 32px; font-weight: 700; color: #23b26d; }
.points-label { font-size: 13px; color: var(--text-muted); }
.exchange-item { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; font-size: 14px; color: var(--text-sub); }
.tip { font-size: 12px; color: var(--text-muted); margin-top: 10px; }
</style>
