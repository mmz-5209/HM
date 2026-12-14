// 统一接口层：所有页面只从这里调后端，不再直接用 mockData
import request from '../utils/request'

// ==================== 用户端 ====================
export const userApi = {
  sendCode: (phone) => request.post('/user/send-code', { phone }),
  loginBySms: (phone, code) => request.post('/user/login', { phone, code }),
  loginByAccount: (username, password) => request.post('/user/login-account', { username, password }),
  register: (data) => request.post('/user/register', data),
  info: () => request.get('/user/info'),
  updateInfo: (data) => request.put('/user/info', data),
  changePassword: (data) => request.put('/user/password', data),
  changePhone: (data) => request.put('/user/phone', data),
  recharge: (amount, payType = '微信支付') => request.post('/user/recharge', { amount, payType }),
  recharges: () => request.get('/user/recharges'),
  vehicles: () => request.get('/user/vehicles'),
  addVehicle: (data) => request.post('/user/vehicle', data),
  deleteVehicle: (id) => request.delete(`/user/vehicle/${id}`),
  uploadAvatar: (file) => {
    const fd = new FormData()
    // 第三个参数指定文件名，带上 .png 后缀，便于后端识别类型
    fd.append('file', file, 'avatar.png')
    // 不手动设置 Content-Type，由浏览器自动带 multipart boundary
    return request.post('/user/avatar', fd)
  },
  notices: () => request.get('/user/notices'),
  noticesUnread: () => request.get('/user/notices/unread'),
  noticesRead: () => request.post('/user/notices/read'),
  readNotice: (id) => request.post(`/user/notices/read/${id}`),
  points: () => request.get('/user/points'),
  exchange: (itemCode) => request.post('/user/points/exchange', { itemCode })
}

export const stationApi = {
  list: (keyword) => request.get('/station/list', { params: { keyword } }),
  detail: (id, params) => request.get(`/station/${id}`, { params }),
  piles: (id) => request.get(`/pile/list/${id}`)
}

export const orderApi = {
  create: (data) => request.post('/order/create', data),
  list: (status = 'all') => request.get('/order/list', { params: { status } }),
  detail: (id) => request.get(`/order/${id}`),
  verify: (data) => request.post('/order/verify', data),
  stop: (orderId) => request.post('/order/stop', { orderId }),
  cancel: (orderId) => request.post('/order/cancel', { orderId })
}

export const faultApi = {
  submit: (data) => request.post('/fault/submit', data),
  list: () => request.get('/fault/list')
}

export const favoriteApi = {
  list: () => request.get('/favorite/list'),
  add: (stationId) => request.post(`/favorite/${stationId}`),
  remove: (stationId) => request.delete(`/favorite/${stationId}`)
}

// ==================== 客服（用户端）====================
export const supportApi = {
  session: () => request.get('/support/session'),
  // 大模型应答较慢，单独放宽到 30 秒，避免普通 10 秒超时先放弃
  send: (content) => request.post('/support/message', { content }, { timeout: 30000 }),
  switchHuman: () => request.post('/support/switch-human'),
  unread: () => request.get('/support/unread'),
  close: () => request.post('/support/close'),
  rate: (score, comment) => request.post('/support/rate', { score, comment })
}

export const statsApi = {
  overview: () => request.get('/stats/overview'),
  predict: (stationId, hour) => request.get('/stats/predict', { params: { station_id: stationId, hour } })
}

// ==================== 管理端 ====================
export const adminApi = {
  login: (username, password) => request.post('/admin/login', { username, password }),
  dashboard: () => request.get('/admin/dashboard'),

  users: (params) => request.get('/admin/users', { params }),
  setUserStatus: (userId, status) => request.post('/admin/user/status', { userId, status }),
  updateUser: (userId, data) => request.put(`/admin/user/${userId}`, data),

  stations: (keyword) => request.get('/admin/stations', { params: { keyword } }),
  addStation: (data) => request.post('/admin/station', data),
  editStation: (id, data) => request.put(`/admin/station/${id}`, data),
  setStationStatus: (stationId, status) => request.post('/admin/station/status', { stationId, status }),
  deleteStation: (id) => request.delete(`/admin/station/${id}`),

  piles: (stationId) => request.get('/admin/piles', { params: { stationId } }),
  addPile: (data) => request.post('/admin/pile', data),
  setPileStatus: (pileId, status) => request.post('/admin/pile/status', { pileId, status }),

  orders: (params) => request.get('/admin/orders', { params }),
  verifyOrder: (data) => request.post('/admin/order/verify', data),
  cancelOrder: (orderId) => request.post('/admin/order/cancel', { orderId }),

  faults: (status) => request.get('/admin/faults', { params: { status } }),
  handleFault: (ticketId, status) => request.post('/admin/fault/handle', { ticketId, status }),

  finance: () => request.get('/admin/finance'),

  getRule: () => request.get('/admin/rule'),
  saveRule: (data) => request.put('/admin/rule', data),

  getSetting: () => request.get('/admin/setting'),
  saveSetting: (data) => request.put('/admin/setting', data),

  // 站内通知
  notices: () => request.get('/admin/notices'),
  noticesUnread: () => request.get('/admin/notices/unread'),
  noticesRead: () => request.post('/admin/notices/read'),
  readNotice: (id) => request.post(`/admin/notices/read/${id}`),

  // 客服会话（管理端）
  supportSessions: () => request.get('/support/admin/sessions'),
  supportMessages: (sessionId) => request.get(`/support/admin/session/${sessionId}/messages`),
  supportReply: (sessionId, content) => request.post('/support/admin/reply', { sessionId, content }),
  supportClose: (sessionId) => request.post(`/support/admin/close/${sessionId}`)
}
