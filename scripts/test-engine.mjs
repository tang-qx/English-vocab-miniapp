import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { INTERVALS, addDays, localToday, isDue, nextProgress } from '../src/engine/srs.js'
import { planSession, settleSession } from '../src/engine/session.js'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const vocab = JSON.parse(readFileSync(resolve(root, 'src/data/vocab.json'), 'utf8'))
const byId = Object.fromEntries(vocab.map((w) => [w.id, w]))

const PROGRESS_KEYS = [
  'wordId', 'stage', 'dueDate', 'wrongCount', 'reviewCount',
  'lastResult', 'lastStudiedAt', 'introducedAt'
]
const RECORD_KEYS = [
  'id', 'timestamp', 'dayKey', 'mode', 'wordId', 'word', 'content', 'result', 'durationMs'
]
const SESSION_KEYS = [
  'id', 'startedAt', 'finishedAt', 'durationMs', 'newCount', 'reviewCount',
  'correctCount', 'wrongCount', 'accuracy', 'records'
]

test('INTERVALS 常量与本地日期工具', () => {
  assert.deepEqual(INTERVALS, [1, 2, 4, 7, 15])
  assert.match(localToday(), /^\d{4}-\d{2}-\d{2}$/)
  assert.equal(addDays('2026-12-24', 1), '2026-12-25')
  assert.equal(addDays('2026-01-31', 1), '2026-02-01')
  assert.equal(addDays('2024-02-28', 1), '2024-02-29')
  assert.equal(addDays('2024-02-28', 2), '2024-03-01')
  assert.equal(addDays('2026-12-31', 1), '2027-01-01')
  assert.equal(addDays('2026-03-01', -1), '2026-02-28')
  assert.equal(addDays('2026-01-01', 15), '2026-01-16')
})

test('isDue 到期判定', () => {
  assert.equal(isDue(null, '2026-12-24'), false)
  assert.equal(isDue({ dueDate: '2026-12-24' }, '2026-12-24'), true)
  assert.equal(isDue({ dueDate: '2026-12-20' }, '2026-12-24'), true)
  assert.equal(isDue({ dueDate: '2026-12-25' }, '2026-12-24'), false)
})

test('SRS 1/2/4/7/15 正确阶梯与 stage 封顶', () => {
  const today = '2026-12-24'
  let p = nextProgress(null, 'correct', today, 'w0001')
  assert.deepEqual(Object.keys(p).sort(), [...PROGRESS_KEYS].sort())
  assert.equal(p.wordId, 'w0001')
  assert.equal(p.stage, 1)
  assert.equal(p.dueDate, '2026-12-25')
  assert.equal(p.wrongCount, 0)
  assert.equal(p.reviewCount, 0)
  assert.equal(p.lastResult, 'correct')
  assert.match(p.lastStudiedAt, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$/)
  assert.equal(p.introducedAt, p.lastStudiedAt)

  const introducedAt = p.introducedAt
  const steps = [
    { from: '2026-12-25', stage: 2, due: '2026-12-27' }, // +2
    { from: '2026-12-27', stage: 3, due: '2026-12-31' }, // +4
    { from: '2026-12-31', stage: 4, due: '2027-01-07' }, // +7 跨月跨年
    { from: '2027-01-07', stage: 5, due: '2027-01-22' }, // +15
    { from: '2027-01-22', stage: 5, due: '2027-02-06' }  // 封顶维持 15 天
  ]
  for (const [i, s] of steps.entries()) {
    p = nextProgress(p, 'correct', s.from, 'w0001')
    assert.equal(p.stage, s.stage)
    assert.equal(p.dueDate, s.due)
    assert.equal(p.reviewCount, i + 1)
    assert.equal(p.introducedAt, introducedAt)
  }
})

test('答错一律次日重现且清 stage', () => {
  const today = '2026-12-24'
  const fresh = nextProgress(null, 'wrong', today, 'w0002')
  assert.equal(fresh.stage, 0)
  assert.equal(fresh.dueDate, '2026-12-25')
  assert.equal(fresh.wrongCount, 1)
  assert.equal(fresh.reviewCount, 0)
  assert.equal(fresh.lastResult, 'wrong')

  const introduced = '2026-12-01T09:00:00+08:00'
  const prior = {
    wordId: 'w0002', stage: 4, dueDate: today,
    wrongCount: 2, reviewCount: 6,
    lastResult: 'correct', lastStudiedAt: introduced, introducedAt: introduced
  }
  const after = nextProgress(prior, 'wrong', today, 'w0002')
  assert.equal(after.stage, 0)
  assert.equal(after.dueDate, '2026-12-25')
  assert.equal(after.wrongCount, 3)
  assert.equal(after.reviewCount, 7)
  assert.equal(after.introducedAt, introduced)
  assert.equal(after.lastResult, 'wrong')

  // 答对后重新爬坡，interval 取答对前 stage=0 → 1 天
  const again = nextProgress(after, 'correct', '2026-12-25', 'w0002')
  assert.equal(again.stage, 1)
  assert.equal(again.dueDate, '2026-12-26')
  assert.equal(again.wrongCount, 3)
})

test('planSession 排序与截断', () => {
  const today = '2026-12-24'
  const mini = vocab.slice(0, 6)
  const progressMap = {
    [mini[0].id]: { wordId: mini[0].id, dueDate: '2026-12-22', stage: 2 },
    [mini[1].id]: { wordId: mini[1].id, dueDate: '2026-12-24', stage: 1 },
    [mini[2].id]: { wordId: mini[2].id, dueDate: '2026-12-25', stage: 3 },
    [mini[3].id]: { wordId: mini[3].id, dueDate: '2026-12-20', stage: 1 }
  }
  const plan = planSession({ vocab: mini, progressMap, today, maxNew: 2, maxReview: 2 })
  assert.deepEqual(plan.reviewWords.map((w) => w.id), [mini[3].id, mini[0].id])
  assert.deepEqual(plan.newWords.map((w) => w.id), [mini[4].id, mini[5].id])

  const all = planSession({ vocab: mini, progressMap, today, maxNew: 10, maxReview: 10 })
  assert.deepEqual(all.reviewWords.map((w) => w.id), [mini[3].id, mini[0].id, mini[1].id])
})

test('settleSession 输出字段与记录生成', () => {
  const startedAt = '2026-12-24T23:20:00+08:00'
  const finishedAt = '2026-12-24T23:30:00+08:00'
  const w1 = byId.w0001
  const w2 = byId.w0002
  const w3 = byId.w0003
  const planned = { newWords: [w1, w2], reviewWords: [w3] }
  const answers = {
    [w1.id]: { result: 'correct', durationMs: 4200 },
    [w2.id]: { result: 'wrong', durationMs: 3100 },
    [w3.id]: { result: 'correct', durationMs: 2500 }
  }
  const progressMap = {
    [w3.id]: {
      wordId: w3.id, stage: 2, dueDate: '2026-12-24',
      wrongCount: 0, reviewCount: 2,
      lastResult: 'correct', lastStudiedAt: '2026-12-20T10:00:00+08:00',
      introducedAt: '2026-12-18T10:00:00+08:00'
    }
  }
  const { session, updatedProgress, records } = settleSession({
    planned, answers, startedAt, finishedAt, progressMap
  })

  assert.deepEqual(Object.keys(session).sort(), [...SESSION_KEYS].sort())
  assert.equal(session.id, 's_20261224_233000')
  assert.equal(session.startedAt, startedAt)
  assert.equal(session.finishedAt, finishedAt)
  assert.equal(session.durationMs, 600000)
  assert.equal(session.newCount, 2)
  assert.equal(session.reviewCount, 1)
  assert.equal(session.correctCount, 2)
  assert.equal(session.wrongCount, 1)
  assert.equal(session.accuracy, 0.67)
  assert.equal(session.records, records)
  assert.equal(records.length, 3)

  for (const r of records) {
    assert.deepEqual(Object.keys(r).sort(), [...RECORD_KEYS].sort())
    assert.equal(r.timestamp, finishedAt)
    assert.equal(r.dayKey, '2026-12-24')
    assert.equal(r.content, `${byId[r.wordId].word} ${byId[r.wordId].phonetic} ${byId[r.wordId].meaning}`)
  }
  assert.deepEqual(records.map((r) => [r.mode, r.wordId, r.result, r.durationMs]), [
    ['new', w1.id, 'correct', 4200],
    ['new', w2.id, 'wrong', 3100],
    ['review', w3.id, 'correct', 2500]
  ])
  assert.match(records[0].id, /^r_20261224_233000_/)

  assert.equal(updatedProgress.length, 3)
  for (const p of updatedProgress) {
    assert.deepEqual(Object.keys(p).sort(), [...PROGRESS_KEYS].sort())
  }
  assert.equal(updatedProgress[0].stage, 1)
  assert.equal(updatedProgress[0].dueDate, '2026-12-25')
  assert.equal(updatedProgress[1].stage, 0)
  assert.equal(updatedProgress[1].dueDate, '2026-12-25')
  assert.equal(updatedProgress[1].wrongCount, 1)
  assert.equal(updatedProgress[2].stage, 3) // 答对前 stage=2 → +4 天
  assert.equal(updatedProgress[2].dueDate, '2026-12-28')
  assert.equal(updatedProgress[2].reviewCount, 3)
  assert.equal(updatedProgress[2].introducedAt, '2026-12-18T10:00:00+08:00')
})
