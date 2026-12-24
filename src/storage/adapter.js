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

function defaultDriver() {
  const uni = typeof globalThis !== 'undefined' ? globalThis.uni : null
  if (uni && typeof uni.getStorageSync === 'function') {
    return {
      getItem: (key) => uni.getStorageSync(key),
      setItem: (key, value) => uni.setStorageSync(key, value),
      removeItem: (key) => uni.removeStorageSync(key)
    }
  }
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
