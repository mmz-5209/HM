import axios from 'axios'

const service = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截：把登录态带到后端
service.interceptors.request.use(config => {
  const phone = localStorage.getItem('userPhone')
  if (phone) {
    // 后端 utils/deps.py 读取 Authorization 头里的手机号来定位当前用户
    config.headers['Authorization'] = phone
    config.headers['user-phone'] = phone // 兼容旧写法
  }
  const adminToken = localStorage.getItem('adminToken')
  if (adminToken) {
    config.headers['admin-token'] = adminToken
  }
  return config
})

// 响应拦截：直接返回 { code, msg, data }
service.interceptors.response.use(
  res => res.data,
  err => {
    const detail = err.response?.data?.detail || err.response?.data?.msg || err.message
    return Promise.reject(new Error(detail))
  }
)

export default service
