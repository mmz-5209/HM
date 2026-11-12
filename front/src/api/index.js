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
  recharge: (amount, payType = '微信支付') => request.post('/user/recharge', { amount, payType }),
  vehicles: () => request.get('/user/vehicles'),
  addVehicle: (data) => request.post('/user/vehicle', data),
  deleteVehicle: (id) => request.delete(`/user/vehicle/${id}`)
}

export const stationApi = {
  list: (keyword) => request.get('/station/list', { params: { keyword } }),
  detail: (id) => request.get(`/station/${id}`),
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
  saveSetting: (data) => request.put('/admin/setting', data)
}
