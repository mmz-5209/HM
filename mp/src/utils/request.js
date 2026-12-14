// 统一请求封装：替代网页端 axios
// 服务地址可在「我的 → 接口地址设置」中切换；默认 http://127.0.0.1:8000
import { getApiBase } from '../config'

function request(options) {
  return new Promise((resolve, reject) => {
    const header = { ...(options.header || {}) }
    const phone = uni.getStorageSync('userPhone')
    if (phone) {
      header['Authorization'] = phone
      header['user-phone'] = phone
    }
    const adminToken = uni.getStorageSync('adminToken')
    if (adminToken) header['admin-token'] = adminToken

    uni.request({
      url: getApiBase() + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      header,
      timeout: options.timeout || 10000,
      success: (res) => {
        if (res.statusCode === 200 && res.data && res.data.code === 200) {
          resolve(res.data)
        } else {
          const msg = (res.data && (res.data.msg || res.data.detail)) || '请求失败'
          if (!options.silent) uni.showToast({ title: msg, icon: 'none' })
          reject(new Error(msg))
        }
      },
      fail: (err) => {
        console.error('[request fail]', options.url, err)
        const errMsg = (err && err.errMsg) || '网络异常，请稍后再试'
        if (!options.silent) uni.showToast({ title: '网络异常，请检查服务地址或后端是否启动', icon: 'none' })
        reject(err)
      }
    })
  })
}

const http = {
  get: (url, data, opts) => request({ url, method: 'GET', data, ...(opts || {}) }),
  post: (url, data, opts) => request({ url, method: 'POST', data, ...(opts || {}) }),
  put: (url, data, opts) => request({ url, method: 'PUT', data, ...(opts || {}) }),
  delete: (url, data, opts) => request({ url, method: 'DELETE', data, ...(opts || {}) })
}

export { http }
export default http
