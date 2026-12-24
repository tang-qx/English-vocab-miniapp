export const INTERVALS = [1, 2, 4, 7, 15]

function pad2(n) {
  return String(n).padStart(2, '0')
}

function formatDay(date) {
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}`
}

// 本地时间 ISO 串（含时区偏移），与 §4.2 / §4.4 一致
function localNowIso(date = new Date()) {
  const offsetMin = -date.getTimezoneOffset()
  const sign = offsetMin >= 0 ? '+' : '-'
  const abs = Math.abs(offsetMin)
  const offset = `${sign}${pad2(Math.floor(abs / 60))}:${pad2(abs % 60)}`
  return `${formatDay(date)}T${pad2(date.getHours())}:${pad2(date.getMinutes())}:${pad2(date.getSeconds())}${offset}`
}

export function localToday() {
  return formatDay(new Date())
}

export function addDays(dayKey, n) {
  const [year, month, day] = dayKey.split('-').map(Number)
  const date = new Date(year, month - 1, day)
  date.setDate(date.getDate() + n)
  return formatDay(date)
}

export function isDue(progress, today) {
  return Boolean(progress && progress.dueDate && progress.dueDate <= today)
}

export function nextProgress(progressOrNull, result, today, wordId = null) {
  if (result !== 'correct' && result !== 'wrong') {
    throw new Error(`Invalid result: ${result}`)
  }

  const now = localNowIso()
  const prev = progressOrNull || null
  const id = prev ? prev.wordId : wordId
  const correct = result === 'correct'

  let stage
  let dueDate
  let wrongCount = (prev ? prev.wrongCount || 0 : 0) + (correct ? 0 : 1)
  let reviewCount = prev ? prev.reviewCount || 0 : 0

  if (!prev) {
    stage = correct ? 1 : 0
    dueDate = addDays(today, INTERVALS[0])
  } else if (correct) {
    const prevStage = prev.stage || 0
    stage = Math.min(prevStage + 1, 5)
    dueDate = addDays(today, INTERVALS[Math.min(prevStage, 4)])
    reviewCount += 1
  } else {
    stage = 0
    dueDate = addDays(today, 1)
    reviewCount += 1
  }

  return {
    wordId: id,
    stage,
    dueDate,
    wrongCount,
    reviewCount,
    lastResult: result,
    lastStudiedAt: now,
    introducedAt: prev ? prev.introducedAt || now : now
  }
}
