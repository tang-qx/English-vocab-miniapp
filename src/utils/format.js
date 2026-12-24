// 日期与时长格式化工具；本地日历日口径与 engine/srs.js 保持一致
import { addDays, localToday } from '../engine/srs.js'

export { addDays, localToday }

export const todayKey = localToday

export function pad2(n) {
  return String(n).padStart(2, '0')
}

// 本地时间 ISO 串（含时区偏移），与 srs.js 内部 localNowIso 同格式
export function localNowIso(date = new Date()) {
  const offsetMin = -date.getTimezoneOffset()
  const sign = offsetMin >= 0 ? '+' : '-'
  const abs = Math.abs(offsetMin)
  const offset = `${sign}${pad2(Math.floor(abs / 60))}:${pad2(abs % 60)}`
  return `${localTodayFromDate(date)}T${pad2(date.getHours())}:${pad2(date.getMinutes())}:${pad2(date.getSeconds())}${offset}`
}

function localTodayFromDate(date) {
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}`
}

// ISO 时间 -> HH:mm
export function formatTime(iso) {
  const match = /T(\d{2}):(\d{2})/.exec(iso || '')
  return match ? `${match[1]}:${match[2]}` : '--:--'
}

// dayKey -> MM-DD
export function formatDayLabel(dayKey) {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(dayKey || '')
  return match ? `${match[2]}-${match[3]}` : ''
}

// dayKey -> 今天 / 昨天 / MM-DD
export function relativeDayLabel(dayKey) {
  if (!dayKey) return ''
  const today = localToday()
  if (dayKey === today) return '今天'
  if (dayKey === addDays(today, -1)) return '昨天'
  return formatDayLabel(dayKey)
}

// dayKey -> 周几（一~日），按本地日期构造，避免 UTC 切日偏差
export function weekdayLabel(dayKey) {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(dayKey || '')
  if (!match) return ''
  const date = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]))
  return ['日', '一', '二', '三', '四', '五', '六'][date.getDay()]
}

// 毫秒 -> X分Y秒（用于总时长）
export function formatDuration(ms) {
  const total = Math.max(0, Math.round((Number(ms) || 0) / 1000))
  const minutes = Math.floor(total / 60)
  const seconds = total % 60
  return `${minutes}分${pad2(seconds)}秒`
}

// 毫秒 -> X.X 秒（用于单条记录耗时）
export function formatDurationSeconds(ms) {
  const seconds = Math.max(0, Number(ms) || 0) / 1000
  return `${seconds.toFixed(1)} 秒`
}

// 从学习记录按 dayKey 统计连续学习天数（今天有记录从今天起算，否则从昨天起算）
export function streakFromRecords(records) {
  const days = new Set()
  for (const record of records || []) {
    if (record && record.dayKey) days.add(record.dayKey)
  }
  if (days.size === 0) return 0

  const today = localToday()
  let cursor = days.has(today) ? today : addDays(today, -1)
  let streak = 0
  while (days.has(cursor)) {
    streak += 1
    cursor = addDays(cursor, -1)
  }
  return streak
}

// 热力图 4 级配色（ui-spec.md §4）
export function heatLevel(totalCount) {
  const count = Number(totalCount) || 0
  if (count <= 0) return 0
  if (count <= 4) return 1
  if (count <= 9) return 2
  return 3
}
