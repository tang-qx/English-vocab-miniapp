// 双端一致的同步存储封装（spec.md §4.7，零第三方依赖）
export const STORAGE_KEYS = {
  PROGRESS: 'ev_progress',
  RECORDS: 'ev_records',
  SUMMARIES: 'ev_summaries',
  SETTINGS: 'ev_settings',
  META: 'ev_meta'
}

// Node 环境的内存回退；与 uni.getStorageSync 无值返回 '' 的行为对齐
function getMemoryFallback() {
  if (typeof globalThis === 'undefined') return new Map()
  if (!(globalThis.__EV_MEM_STORAGE__ instanceof Map)) {
    globalThis.__EV_MEM_STORAGE__ = new Map()
  }
  return globalThis.__EV_MEM_STORAGE__
}

function resolveWxApi() {
  // 小程序原生全局 wx（H5 端不编译该分支，避免打包器把 wx 误映射为未定义变量）
  // #ifndef H5
  try {
    if (typeof wx !== 'undefined' && wx && typeof wx.getStorageSync === 'function') return wx
  } catch (e) {}
  // #endif
  const g = typeof globalThis !== 'undefined' ? globalThis : null
  return g && g.wx && typeof g.wx.getStorageSync === 'function' ? g.wx : null
}

function defaultDriver() {
  const g = typeof globalThis !== 'undefined' ? globalThis : null
  // 1) 运行时全局 uni（部分端会挂载完整实现；H5 下 window.uni 为空壳，需校验方法）
  const uni = g ? g.uni : null
  if (uni && typeof uni.getStorageSync === 'function' && typeof uni.setStorageSync === 'function') {
    return {
      getItem: (key) => uni.getStorageSync(key),
      setItem: (key, value) => uni.setStorageSync(key, value),
      removeItem: (key) => uni.removeStorageSync(key)
    }
  }
  // 2) 微信小程序原生持久化存储（wx.setStorageSync / wx.getStorageSync 跨页面、重启后仍在）
  const wxApi = resolveWxApi()
  if (wxApi) {
    return {
      getItem: (key) => wxApi.getStorageSync(key),
      setItem: (key, value) => wxApi.setStorageSync(key, value),
      removeItem: (key) => wxApi.removeStorageSync(key)
    }
  }
  // 3) H5：直接落 localStorage，刷新/重新进入页面后数据仍在
  if (typeof localStorage !== 'undefined' && typeof localStorage.getItem === 'function') {
    return {
      getItem: (key) => localStorage.getItem(key),
      setItem: (key, value) => localStorage.setItem(key, String(value)),
      removeItem: (key) => localStorage.removeItem(key)
    }
  }
  // 4) Node/测试环境内存回退
  const mem = getMemoryFallback()
  return {
    getItem: (key) => (mem.has(key) ? mem.get(key) : ''),
    setItem: (key, value) => { mem.set(key, value) },
    removeItem: (key) => { mem.delete(key) }
  }
}

export function createAdapter(driver = null) {
  const resolve = () => driver || defaultDriver()
  return {
    getItem(key, defaultValue = null) {
      try {
        const value = resolve().getItem(key)
        // uni.getStorageSync 无值时返回 ''，规范为 defaultValue
        if (value === '' || value === undefined || value === null) return defaultValue
        return value
      } catch {
        return defaultValue
      }
    },
    setItem(key, value) {
      try {
        resolve().setItem(key, value)
        return true
      } catch {
        return false
      }
    },
    removeItem(key) {
      try {
        resolve().removeItem(key)
        return true
      } catch {
        return false
      }
    }
  }
}

const defaultAdapter = createAdapter()

export const getItem = (key, defaultValue = null) => defaultAdapter.getItem(key, defaultValue)
export const setItem = (key, value) => defaultAdapter.setItem(key, value)
export const removeItem = (key) => defaultAdapter.removeItem(key)

export default defaultAdapter
