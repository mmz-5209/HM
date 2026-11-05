import axios from 'axios'
import { ElMessage } from 'element-plus'

const service = axios.create({
  baseURL: '/api',
  timeout: 5000
})

// 请求拦截器
service.interceptors.request.use(config => {
  config.headers['Authorization'] = localStorage.getItem('userPhone') || ''
  return config
})

// 响应拦截器
service.interceptors.response.use(
  res => res.data,
  err => {
    ElMessage.error(err.message || '请求失败')
    return Promise.reject(err)
  }
)

export default service

// ==================== 内置Mock数据（无需后端直接运行） ====================
export const mockData = {
  // 站点列表
  stations: [
    { id: 1, name: '渝北中央公园充电站', address: '重庆市渝北区中央公园', totalPiles: 8, freePiles: 5, price: 1.2, type: '快充', status: 1 },
    { id: 2, name: '沙坪坝三峡广场站', address: '重庆市沙坪坝区三峡广场', totalPiles: 12, freePiles: 3, price: 1.0, type: '慢充', status: 1 },
    { id: 3, name: '江北观音桥站', address: '重庆市江北区观音桥', totalPiles: 10, freePiles: 0, price: 1.5, type: '快充', status: 1 }
  ],
  // 订单列表
  orders: [
    {
      id: 'ORD20261105001',
      stationName: '渝北中央公园充电站',
      pileNo: 'A03',
      password: '382910',
      expectArriveTime: '2026-11-05 14:00:00',
      expectLeaveTime: '2026-11-05 15:30:00',
      prePayAmount: 108,
      actualChargeFee: 0,
      refundAmount: 0,
      status: 0, // 0待核销 1充电中 2已完成 3已取消
      endType: 0
    }
  ],
  // 用户信息
  userInfo: {
    phone: '13800138000',
    nickname: '充电用户',
    balance: 200.50,
    carList: [
      { id: 1, plateNum: '渝A12345', type: '特斯拉Model 3', connector: '国标快充' }
    ]
  }
}
