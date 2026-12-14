<template>
  <view class="page-pad">
    <view class="card">
      <view class="card-title">后端服务地址</view>
      <view class="current">当前：{{ current }}</view>
      <input class="input" v-model="draft" placeholder="例如 http://192.168.1.20:8000" placeholder-class="ph" />
      <view class="quick">
        <view class="chip" @click="draft = defaultBase">模拟器本机</view>
        <view class="chip" @click="draft = 'http://' + lanExample">局域网示例</view>
      </view>
      <button class="btn-primary" :loading="saving" @click="save">保存并重启小程序</button>
      <button class="btn-plain reset" @click="reset">恢复默认</button>
    </view>

    <view class="card tips">
      <view class="card-title">使用说明</view>
      <view class="tip">1. 微信开发者工具模拟器：保持默认 http://127.0.0.1:8000，并勾选「不校验合法域名」。</view>
      <view class="tip">2. 真机预览：手机与电脑需在同一 Wi-Fi，把地址改成电脑的局域网 IP，例如 http://192.168.1.20:8000。</view>
      <view class="tip">3. 后端需监听 0.0.0.0：uvicorn main:app --host 0.0.0.0 --port 8000，并放行防火墙 8000 端口。</view>
      <view class="tip">4. 正式上线：必须使用已备案的 HTTPS 域名，并在微信公众平台配置 request 合法域名。</view>
      <view class="tip">5. 修改地址后请重新编译或退出小程序再进入，确保所有页面使用新地址。</view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { getApiBase, setApiBase, resetApiBase, DEFAULT_API_BASE } from '../../config'

const defaultBase = DEFAULT_API_BASE
const lanExample = '172.20.10.4:8000'
const current = ref(getApiBase())
const draft = ref(current.value)
const saving = ref(false)

const save = () => {
  if (!setApiBase(draft.value)) {
    return uni.showToast({ title: '请输入有效的服务地址', icon: 'none' })
  }
  saving.value = true
  uni.showModal({
    title: '设置成功',
    content: '建议重新编译或退出小程序后重新进入，使所有页面生效。',
    showCancel: false,
    success: () => {
      current.value = getApiBase()
      saving.value = false
    },
  })
}

const reset = () => {
  current.value = resetApiBase()
  draft.value = current.value
  uni.showToast({ title: '已恢复默认地址', icon: 'none' })
}
</script>

<style scoped>
.current { font-size: 24rpx; color: #6b7280; margin-bottom: 20rpx; word-break: break-all; }
.quick { display: flex; gap: 16rpx; margin: 20rpx 0; }
.chip { padding: 12rpx 24rpx; background: #f5f7fa; border-radius: 12rpx; font-size: 24rpx; color: #6b7280; }
.reset { margin-top: 16rpx; }
.tips .tip { font-size: 24rpx; color: #6b7280; line-height: 1.7; margin-bottom: 12rpx; }
</style>
