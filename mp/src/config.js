// 统一接口地址配置。
// 接口地址已固定为热点模式地址，真机连热点即可使用，不再读取本地存储里的旧地址。
const STORAGE_KEY = 'apiBaseUrl'
export const DEFAULT_API_BASE = 'http://172.20.10.4:8000'

function normalizeBase(input) {
  let value = String(input || '').trim()
  if (!value) return ''
  if (!/^https?:\/\//i.test(value)) value = 'http://' + value
  return value.replace(/\/+$/, '')
}

// 强制固定地址：忽略本地存储里的旧值，避免真机一直连错地址
export function getApiBase() {
  return DEFAULT_API_BASE
}

export function setApiBase(input) {
  const normalized = normalizeBase(input)
  if (!normalized) return false
  uni.setStorageSync(STORAGE_KEY, normalized)
  return true
}

export function resetApiBase() {
  uni.removeStorageSync(STORAGE_KEY)
  return DEFAULT_API_BASE
}

export function apiUrl(path) {
  const suffix = String(path || '').trim()
  return getApiBase() + (suffix.startsWith('/') ? suffix : '/' + suffix)
}
