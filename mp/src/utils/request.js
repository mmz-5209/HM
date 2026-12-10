// 统一请求封装：替代网页端 axios
// 开发期在微信开发者工具勾选「不校验合法域名」即可连本地后端
const BASE_URL = 'http://127.0.0.1:8000'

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
      url: BASE_URL + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      header,
      timeout: 10000,
      success: (res) => {
        if (res.statusCode === 200 && res.data && res.data.code === 200) {
          resolve(res.data)
        } else {
          const msg = (res.data && (res.data.msg || res.data.detail)) || '请求失败'
          uni.showToast({ title: msg, icon: 'none' })
          reject(new Error(msg))
        }
      },
      fail: (err) => {
        console.error('[request fail]', options.url, err)
        const errMsg = (err && err.errMsg) || '网络异常，请稍后再试'
        uni.showToast({ title: errMsg, icon: 'none' })
        reject(err)
      }
    })
  })
}

const http = {
  get: (url, data) => request({ url, method: 'GET', data }),
  post: (url, data) => request({ url, method: 'POST', data }),
  put: (url, data) => request({ url, method: 'PUT', data }),
  delete: (url, data) => request({ url, method: 'DELETE', data })
}

export { http }
export default http
