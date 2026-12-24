// 业务仓储：本地优先、损坏 JSON 容错、云同步不介入核心闭环（spec.md §4.7）
import defaultAdapter, { STORAGE_KEYS } from './adapter.js'
import { addDays, localToday } from '../engine/srs.js'

const DEFAULT_SETTINGS = { cloudSyncEnabled: false }

function isPlainObject(value) {
  return Boolean(value) && typeof value === 'object' && !Array.isArray(value)
}

function readValue(adapter, key, fallback) {
  const raw = adapter.getItem(key, null)
  if (raw === null || raw === undefined || raw === '') return fallback
  let parsed = raw
  if (typeof raw === 'string') {
    try {
      parsed = JSON.parse(raw)
    } catch {
      return fallback
    }
  }
  return parsed === null || parsed === undefined ? fallback : parsed
}

function readObject(adapter, key) {
  const value = readValue(adapter, key, {})
  return isPlainObject(value) ? value : {}
}

function readArray(adapter, key) {
  const value = readValue(adapter, key, [])
  return Array.isArray(value) ? value : []
}

function writeValue(adapter, key, value) {
  return adapter.setItem(key, JSON.stringify(value))
}

function deriveSummary(dayKey, records) {
  const items = records.filter((r) => r && r.dayKey === dayKey)
  const totalCount = items.length
  const correctCount = items.filter((r) => r.result === 'correct').length
  const wrongCount = items.filter((r) => r.result === 'wrong').length
  const accuracy = totalCount ? Math.round((correctCount / totalCount) * 100) / 100 : 0
  const totalDurationMs = items.reduce((sum, r) => sum + (Number(r.durationMs) || 0), 0)
  const newCount = items.filter((r) => r.mode === 'new').length
  const reviewCount = items.filter((r) => r.mode === 'review').length
  return {
    dayKey,
    totalCount,
    correctCount,
    wrongCount,
    accuracy,
    totalDurationMs,
    newCount,
    reviewCount
  }
}

export function createRepository(adapter = defaultAdapter) {
  function getProgress(wordId) {
    const map = readObject(adapter, STORAGE_KEYS.PROGRESS)
    return isPlainObject(map[wordId]) ? map[wordId] : null
  }

  function getAllProgress() {
    return readObject(adapter, STORAGE_KEYS.PROGRESS)
  }

  function saveProgress(progress) {
    if (!isPlainObject(progress) || !progress.wordId) return false
    const map = readObject(adapter, STORAGE_KEYS.PROGRESS)
    const wordId = progress.wordId
    map[wordId] = { ...(isPlainObject(map[wordId]) ? map[wordId] : {}), ...progress }
    return writeValue(adapter, STORAGE_KEYS.PROGRESS, map)
  }

  function appendRecord(record) {
    if (!isPlainObject(record)) return false
    const normalized = { ...record }
    if (!normalized.dayKey && typeof normalized.timestamp === 'string') {
      normalized.dayKey = normalized.timestamp.slice(0, 10)
    }
    if (!normalized.dayKey) return false
    const records = readArray(adapter, STORAGE_KEYS.RECORDS)
    records.push(normalized)
    const ok = writeValue(adapter, STORAGE_KEYS.RECORDS, records)
    // 同步更新该日汇总缓存，避免缓存与明细不一致
    const summaries = readObject(adapter, STORAGE_KEYS.SUMMARIES)
    summaries[normalized.dayKey] = deriveSummary(normalized.dayKey, records)
    writeValue(adapter, STORAGE_KEYS.SUMMARIES, summaries)
    return ok
  }

  function getAllRecords() {
    return readArray(adapter, STORAGE_KEYS.RECORDS)
  }

  function getRecordsByDay(dayKey) {
    if (!dayKey) return []
    return getAllRecords().filter((r) => r && r.dayKey === dayKey)
  }

  function getRecordsRange(startDay, endDay) {
    return getAllRecords().filter((r) => {
      if (!r || !r.dayKey) return false
      if (startDay && r.dayKey < startDay) return false
      if (endDay && r.dayKey > endDay) return false
      return true
    })
  }

  function getDailySummary(dayKey) {
    const key = dayKey || localToday()
    const summaries = readObject(adapter, STORAGE_KEYS.SUMMARIES)
    const cached = summaries[key]
    if (isPlainObject(cached) && typeof cached.totalCount === 'number') {
      return { ...cached }
    }
    const summary = deriveSummary(key, getAllRecords())
    summaries[key] = summary
    writeValue(adapter, STORAGE_KEYS.SUMMARIES, summaries)
    return summary
  }

  function getDailySummaries(days = 7) {
    const count = Math.max(0, Math.floor(Number(days) || 0))
    const today = localToday()
    const result = []
    for (let i = count - 1; i >= 0; i -= 1) {
      result.push(getDailySummary(addDays(today, -i)))
    }
    return result
  }

  function getSettings() {
    return { ...DEFAULT_SETTINGS, ...readObject(adapter, STORAGE_KEYS.SETTINGS) }
  }

  function setSettings(partial) {
    if (!isPlainObject(partial)) return false
    return writeValue(adapter, STORAGE_KEYS.SETTINGS, {
      ...getSettings(),
      ...partial
    })
  }

  function getMeta() {
    return readObject(adapter, STORAGE_KEYS.META)
  }

  function setMeta(partial) {
    if (!isPlainObject(partial)) return false
    return writeValue(adapter, STORAGE_KEYS.META, { ...getMeta(), ...partial })
  }

  function clearAll() {
    let ok = true
    for (const key of Object.values(STORAGE_KEYS)) {
      if (adapter.removeItem(key) === false) ok = false
    }
    return ok
  }

  return {
    getProgress,
    getAllProgress,
    saveProgress,
    appendRecord,
    getRecordsByDay,
    getAllRecords,
    getRecordsRange,
    getDailySummary,
    getDailySummaries,
    getSettings,
    setSettings,
    getMeta,
    setMeta,
    clearAll
  }
}

const defaultRepository = createRepository(defaultAdapter)

export const {
  getProgress,
  getAllProgress,
  saveProgress,
  appendRecord,
  getRecordsByDay,
  getAllRecords,
  getRecordsRange,
  getDailySummary,
  getDailySummaries,
  getSettings,
  setSettings,
  getMeta,
  setMeta,
  clearAll
} = defaultRepository

export default defaultRepository
