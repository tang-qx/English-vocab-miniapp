import { isDue, nextProgress } from './srs.js'

function getProgress(progressMap, wordId) {
  if (!progressMap) return null
  return progressMap instanceof Map ? progressMap.get(wordId) || null : progressMap[wordId] || null
}

function dayKeyFromIso(iso) {
  const match = /^(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2}):(\d{2})/.exec(iso || '')
  return match ? match[1] : null
}

function timeCompact(iso) {
  const match = /^(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2}):(\d{2})/.exec(iso || '')
  return match ? `${match[1].replace(/-/g, '')}_${match[2]}${match[3]}${match[4]}` : null
}

export function planSession({ vocab, progressMap, today, maxNew = 10, maxReview = 20 }) {
  const reviewWords = vocab
    .filter((word) => isDue(getProgress(progressMap, word.id), today))
    .sort((a, b) => {
      const da = getProgress(progressMap, a.id).dueDate
      const db = getProgress(progressMap, b.id).dueDate
      return da < db ? -1 : da > db ? 1 : 0
    })
    .slice(0, maxReview)

  const newWords = vocab
    .filter((word) => !getProgress(progressMap, word.id))
    .slice(0, maxNew)

  return { newWords, reviewWords }
}

export function settleSession({ planned, answers, startedAt, finishedAt, progressMap }) {
  const finishedKey = timeCompact(finishedAt)
  const dayKey = dayKeyFromIso(finishedAt)
  const sessionId = finishedKey ? `s_${finishedKey}` : `s_${Date.now()}`
  const durationMs = Math.max(0, Date.parse(finishedAt) - Date.parse(startedAt)) || 0

  const groups = [
    { words: (planned && planned.newWords) || [], mode: 'new' },
    { words: (planned && planned.reviewWords) || [], mode: 'review' }
  ]

  const records = []
  const updatedProgress = []
  let correctCount = 0
  let wrongCount = 0
  let newCount = 0
  let reviewCount = 0

  for (const { words, mode } of groups) {
    for (const word of words) {
      const answer = answers && answers[word.id]
      if (!answer) continue

      const result = answer.result
      const prev = mode === 'review'
        ? getProgress(progressMap, word.id) || {
            wordId: word.id,
            stage: 0,
            dueDate: dayKey || startedAt.slice(0, 10),
            wrongCount: 0,
            reviewCount: 0,
            introducedAt: null
          }
        : null

      const progress = nextProgress(prev, result, dayKey || startedAt.slice(0, 10), word.id)
      updatedProgress.push(progress)

      const suffix = finishedKey ? `${finishedKey}_${word.id}` : `${Date.now()}_${word.id}`
      records.push({
        id: `r_${suffix}`,
        timestamp: finishedAt,
        dayKey: dayKey || startedAt.slice(0, 10),
        mode,
        wordId: word.id,
        word: word.word,
        content: `${word.word} ${word.phonetic} ${word.meaning}`,
        result,
        durationMs: Number(answer.durationMs) || 0
      })

      if (result === 'correct') correctCount += 1
      else wrongCount += 1
      if (mode === 'new') newCount += 1
      else reviewCount += 1
    }
  }

  const total = records.length
  const accuracy = total ? Math.round((correctCount / total) * 100) / 100 : 0

  return {
    session: {
      id: sessionId,
      startedAt,
      finishedAt,
      durationMs,
      newCount,
      reviewCount,
      correctCount,
      wrongCount,
      accuracy,
      records
    },
    updatedProgress,
    records
  }
}
