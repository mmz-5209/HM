import { reactive } from 'vue'

// 全局共享的当前用户头像：换头像后，头部、个人中心、首页等所有引用处同步更新
export const userStore = reactive({
  avatar: localStorage.getItem('userAvatar') || ''
})

// 更新头像：同时写全局状态和本地缓存，退出登录时可传空串清空
export function setAvatar(url) {
  userStore.avatar = url || ''
  if (url) {
    localStorage.setItem('userAvatar', url)
  } else {
    localStorage.removeItem('userAvatar')
  }
}
