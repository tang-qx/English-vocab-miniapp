// 跨页会话传递：模块内变量持有当前 planned 与结算结果，避免 URL 传大 JSON 超限。
// 额外写入临时 storage 作为小程序页面重载兜底；任一环节缺失时页面温和提示重新学习。
const BUS_KEY = 'ev_session_bus'

let pending = null
let resultSummary = null
let loaded = false

function readStorage() {
  try {
    if (typeof uni === 'undefined' || typeof uni.getStorageSync !== 'function') return null
    const raw = uni.getStorageSync(BUS_KEY)
    if (!raw) return null
    return typeof raw === 'string' ? JSON.parse(raw) : raw
  } catch {
    return null
  }
}

function writeStorage() {
  try {
    if (typeof uni === 'undefined' || typeof uni.setStorageSync !== 'function') return
    uni.setStorageSync(BUS_KEY, JSON.stringify({ pending, result: resultSummary }))
  } catch {
    // 存储失败时退化为纯内存传递，不阻塞闭环
  }
}

function ensureLoaded() {
  if (loaded) return
  loaded = true
  const stored = readStorage()
  if (stored) {
    if (!pending && stored.pending) pending = stored.pending
    if (!resultSummary && stored.result) resultSummary = stored.result
  }
}

export function setPendingSession(data) {
  pending = data || null
  loaded = true
  writeStorage()
}

export function getPendingSession() {
  ensureLoaded()
  return pending
}

export function clearPendingSession() {
  pending = null
  loaded = true
  writeStorage()
}

export function setResultSummary(session) {
  resultSummary = session || null
  loaded = true
  writeStorage()
}

export function getResultSummary() {
  ensureLoaded()
  return resultSummary
}

export function clearResultSummary() {
  resultSummary = null
  loaded = true
  writeStorage()
}

export function clearSessionBus() {
  pending = null
  resultSummary = null
  loaded = true
  try {
    if (typeof uni !== 'undefined' && typeof uni.removeStorageSync === 'function') {
      uni.removeStorageSync(BUS_KEY)
    }
  } catch {
    // 忽略清理异常
  }
}
