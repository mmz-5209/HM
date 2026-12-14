import { http } from '../utils/request'

// ==================== 用户端 ====================
export const userApi = {
  sendCode: (phone) => http.post('/user/send-code', { phone }),
  login: (phone, code) => http.post('/user/login', { phone, code }),
  loginByAccount: (username, password) => http.post('/user/login-account', { username, password }),
  register: (data) => http.post('/user/register', data),
  info: () => http.get('/user/info'),
  updateInfo: (data) => http.put('/user/info', data),
  changePassword: (data) => http.put('/user/password', data),
  changePhone: (data) => http.put('/user/phone', data),
  recharge: (amount, payType = '微信支付') => http.post('/user/recharge', { amount, payType }),
  recharges: () => http.get('/user/recharges'),
  notices: () => http.get('/user/notices'),
  noticesUnread: () => http.get('/user/notices/unread'),
  noticesRead: () => http.post('/user/notices/read'),
  readNotice: (id) => http.post(`/user/notices/read/${id}`),
  points: () => http.get('/user/points'),
  exchange: (itemCode) => http.post('/user/points/exchange', { itemCode }),
  vehicles: () => http.get('/user/vehicles'),
  addVehicle: (data) => http.post('/user/vehicle', data),
  deleteVehicle: (id) => http.delete(`/user/vehicle/${id}`)
}

export const stationApi = {
  list: (keyword) => http.get('/station/list', { keyword }),
  detail: (id, params) => http.get(`/station/${id}`, params || {}),
  piles: (id) => http.get(`/pile/list/${id}`)
}

export const orderApi = {
  create: (data) => http.post('/order/create', data),
  list: (status = 'all') => http.get('/order/list', { status }),
  detail: (id) => http.get(`/order/${id}`),
  verify: (data) => http.post('/order/verify', data),
  stop: (orderId) => http.post('/order/stop', { orderId }),
  cancel: (orderId) => http.post('/order/cancel', { orderId })
}

export const faultApi = {
  submit: (data) => http.post('/fault/submit', data),
  list: () => http.get('/fault/list')
}

export const favoriteApi = {
  list: () => http.get('/favorite/list'),
  add: (stationId) => http.post(`/favorite/${stationId}`),
  remove: (stationId) => http.delete(`/favorite/${stationId}`)
}

export const supportApi = {
  session: () => http.get('/support/session'),
  // 大模型应答较慢，单独放宽到 30 秒，避免普通 10 秒超时先放弃
  send: (content) => http.post('/support/message', { content }, { timeout: 30000 }),
  switchHuman: () => http.post('/support/switch-human'),
  close: () => http.post('/support/close'),
  rate: (score, comment) => http.post('/support/rate', { score, comment }),
  unread: () => http.get('/support/unread')
}

// ==================== 管理端 ====================
export const adminApi = {
  login: (username, password) => http.post('/admin/login', { username, password }),
  dashboard: () => http.get('/admin/dashboard'),

  users: (params) => http.get('/admin/users', params),
  setUserStatus: (userId, status) => http.post('/admin/user/status', { userId, status }),
  updateUser: (userId, data) => http.put(`/admin/user/${userId}`, data),

  stations: (keyword) => http.get('/admin/stations', { keyword }),
  addStation: (data) => http.post('/admin/station', data),
  editStation: (id, data) => http.put(`/admin/station/${id}`, data),
  setStationStatus: (stationId, status) => http.post('/admin/station/status', { stationId, status }),
  deleteStation: (id) => http.delete(`/admin/station/${id}`),

  piles: (stationId) => http.get('/admin/piles', { stationId }),
  addPile: (data) => http.post('/admin/pile', data),
  setPileStatus: (pileId, status) => http.post('/admin/pile/status', { pileId, status }),

  orders: (params) => http.get('/admin/orders', params),
  verifyOrder: (data) => http.post('/admin/order/verify', data),
  cancelOrder: (orderId) => http.post('/admin/order/cancel', { orderId }),

  faults: (status) => http.get('/admin/faults', { status }),
  handleFault: (ticketId, status) => http.post('/admin/fault/handle', { ticketId, status }),

  finance: () => http.get('/admin/finance'),

  getRule: () => http.get('/admin/rule'),
  saveRule: (data) => http.put('/admin/rule', data),
  getSetting: () => http.get('/admin/setting'),
  saveSetting: (data) => http.put('/admin/setting', data),

  supportSessions: () => http.get('/support/admin/sessions'),
  supportMessages: (sessionId) => http.get(`/support/admin/session/${sessionId}/messages`),
  supportReply: (sessionId, content) => http.post('/support/admin/reply', { sessionId, content }),
  supportClose: (sessionId) => http.post(`/support/admin/close/${sessionId}`)
}
