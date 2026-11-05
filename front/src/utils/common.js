// 生成6位唯一预约密码（模拟）
export function generatePassword() {
  return String(Math.floor(100000 + Math.random() * 900000))
}

// 计算预计离开时间
export function calcLeaveTime(arriveTime, chargeHours) {
  const arrive = new Date(arriveTime)
  arrive.setMinutes(arrive.getMinutes() + chargeHours * 60)
  return arrive
}

// 计算退费金额
export function calcRefund(prePayAmount, pricePerMin, actualMinutes) {
  const actualFee = actualMinutes * pricePerMin
  const refund = prePayAmount - actualFee
  return refund > 0 ? Number(refund.toFixed(2)) : 0
}

// 格式化时间
export function formatTime(date) {
  const d = new Date(date)
  const pad = n => n.toString().padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

// 全局规则配置（默认值，可从管理端同步）
export const defaultRules = {
  arriveBuffer: 15,    // 到达前缓冲15分钟
  arriveTimeout: 10,   // 到达超时10分钟
  leaveBuffer: 10,     // 离场缓冲10分钟
  minChargeDuration: 15, // 最低计费15分钟
  overtimeFee: 0.5     // 超时占位费 0.5元/分钟
}
