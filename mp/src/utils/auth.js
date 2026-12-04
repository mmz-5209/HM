// 登录态与角色判断：用户态 / 管理员态分开存储
export const getUserPhone = () => uni.getStorageSync('userPhone')
export const setUserPhone = (phone) => uni.setStorageSync('userPhone', phone)

export const getAdminToken = () => uni.getStorageSync('adminToken')
export const setAdminToken = (token) => uni.setStorageSync('adminToken', token)

export const isUserLogin = () => !!uni.getStorageSync('userPhone')
export const isAdminLogin = () => !!uni.getStorageSync('adminToken')

export const clearAuth = () => {
  uni.removeStorageSync('userPhone')
  uni.removeStorageSync('adminToken')
}
