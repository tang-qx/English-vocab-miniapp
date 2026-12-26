import test from 'node:test'
import assert from 'node:assert/strict'
import {
  STORAGE_KEYS, getItem, setItem, removeItem, createAdapter
} from '../src/storage/adapter.js'
import { createRepository } from '../src/storage/repository.js'
import {
  isEnabled, setEnabled, push, pull, createCloudSync
} from '../src/storage/cloudSync.js'
import {
  CLOUD_ENV_ID, isCloudConfigured, isPlaceholderCloudEnvId,
  isH5Runtime, isCloudSyncAvailable, getCloudConfig
} from '../src/config/cloud.js'
import { localToday, addDays } from '../src/engine/srs.js'

function createMemoryDriver() {
  const store = new Map()
  return {
    store,
    getItem(key) { return store.has(key) ? store.get(key) : '' },
    setItem(key, value) { store.set(key, String(value)) },
    removeItem(key) { store.delete(key) }
  }
}

function makeRecord(dayKey, wordId, result, mode, durationMs) {
  return {
    id: `r_${dayKey.replace(/-/g, '')}_${wordId}`,
    timestamp: `${dayKey}T23:30:00+08:00`,
    dayKey,
    mode,
    wordId,
    word: wordId,
    content: `${wordId} /test/ 测试`,
    result,
    durationMs
  }
}

test('adapter：STORAGE_KEYS、读写删与空值规范', () => {
  assert.deepEqual(STORAGE_KEYS, {
    PROGRESS: 'ev_progress',
    RECORDS: 'ev_records',
    SUMMARIES: 'ev_summaries',
    SETTINGS: 'ev_settings',
    META: 'ev_meta'
  })

  const driver = createMemoryDriver()
  const ad = createAdapter(driver)
  assert.equal(ad.getItem('missing'), null)
  assert.equal(ad.getItem('missing', 'DEF'), 'DEF')
  assert.equal(ad.setItem('k', 'v'), true)
  assert.equal(ad.getItem('k'), 'v')
  assert.equal(ad.setItem('k', ''), true)
  assert.equal(ad.getItem('k', 'DEF'), 'DEF')
  assert.equal(ad.removeItem('k'), true)
  assert.equal(ad.getItem('k'), null)
})

test('adapter：驱动异常回退不抛出', () => {
  const broken = createAdapter({
    getItem() { throw new Error('read fail') },
    setItem() { throw new Error('write fail') },
    removeItem() { throw new Error('remove fail') }
  })
  assert.equal(broken.getItem('k', 'fallback'), 'fallback')
  assert.equal(broken.getItem('k'), null)
  assert.equal(broken.setItem('k', 'v'), false)
  assert.equal(broken.removeItem('k'), false)
})

test('adapter：默认驱动 Node 回退与 uni API 行为', () => {
  assert.equal(setItem('ev_test_node_fallback', 'ok'), true)
  assert.equal(getItem('ev_test_node_fallback'), 'ok')
  assert.equal(removeItem('ev_test_node_fallback'), true)
  assert.equal(getItem('ev_test_node_fallback'), null)

  const calls = []
  const fakeUni = {
    getStorageSync(key) { calls.push(['get', key]); return 'uni-value' },
    setStorageSync(key, value) { calls.push(['set', key, value]) },
    removeStorageSync(key) { calls.push(['remove', key]) }
  }
  const saved = globalThis.uni
  globalThis.uni = fakeUni
  try {
    assert.equal(getItem('ev_x', 'DEF'), 'uni-value')
    assert.equal(setItem('ev_x', 'v'), true)
    assert.equal(removeItem('ev_x'), true)
    assert.deepEqual(calls, [
      ['get', 'ev_x'],
      ['set', 'ev_x', 'v'],
      ['remove', 'ev_x']
    ])
  } finally {
    if (saved === undefined) delete globalThis.uni
    else globalThis.uni = saved
  }
})

test('progress：增改与按 wordId 合并，损坏 JSON 容错', () => {
  const driver = createMemoryDriver()
  const repo = createRepository(createAdapter(driver))
  assert.equal(repo.getProgress('w0001'), null)
  assert.deepEqual(repo.getAllProgress(), {})

  const p1 = {
    wordId: 'w0001', stage: 1, dueDate: '2026-12-25',
    wrongCount: 0, reviewCount: 0, lastResult: 'correct',
    lastStudiedAt: '2026-12-24T23:30:00+08:00',
    introducedAt: '2026-12-24T23:30:00+08:00'
  }
  assert.equal(repo.saveProgress(p1), true)
  assert.equal(repo.saveProgress({ wordId: 'w0001', stage: 2, dueDate: '2026-12-27' }), true)
  const merged = repo.getProgress('w0001')
  assert.equal(merged.stage, 2)
  assert.equal(merged.dueDate, '2026-12-27')
  assert.equal(merged.wrongCount, 0)
  assert.equal(merged.reviewCount, 0)
  assert.equal(merged.introducedAt, p1.introducedAt)
  assert.equal(merged.lastResult, 'correct')

  assert.equal(repo.saveProgress({ wordId: 'w0002', stage: 1 }), true)
  assert.deepEqual(Object.keys(repo.getAllProgress()).sort(), ['w0001', 'w0002'])
  assert.equal(repo.saveProgress({ stage: 3 }), false)

  driver.store.set(STORAGE_KEYS.PROGRESS, '{bad json')
  assert.deepEqual(repo.getAllProgress(), {})
  assert.equal(repo.getProgress('w0001'), null)
})

test('record：追加、按天查询、字典序闭区间查询', () => {
  const driver = createMemoryDriver()
  const repo = createRepository(createAdapter(driver))
  const rows = [
    makeRecord('2026-12-22', 'w0001', 'correct', 'new', 1000),
    makeRecord('2026-12-23', 'w0002', 'wrong', 'new', 2000),
    makeRecord('2026-12-24', 'w0003', 'correct', 'review', 3000),
    makeRecord('2026-12-24', 'w0004', 'correct', 'new', 4000),
    makeRecord('2026-12-25', 'w0005', 'wrong', 'review', 5000),
    makeRecord('2026-12-26', 'w0006', 'correct', 'review', 6000)
  ]
  for (const r of rows) assert.equal(repo.appendRecord(r), true)
  assert.equal(repo.appendRecord(null), false)
  assert.equal(repo.appendRecord({ wordId: 'w0007' }), false)
  assert.equal(repo.getAllRecords().length, 6)
  assert.deepEqual(repo.getRecordsByDay('2026-12-24').map((r) => r.wordId), ['w0003', 'w0004'])
  assert.deepEqual(repo.getRecordsByDay('2026-12-01'), [])
  assert.deepEqual(
    repo.getRecordsRange('2026-12-23', '2026-12-25').map((r) => r.dayKey),
    ['2026-12-23', '2026-12-24', '2026-12-24', '2026-12-25']
  )
  assert.deepEqual(repo.getRecordsRange('2026-12-24', '2026-12-24'), rows.slice(2, 4))

  driver.store.set(STORAGE_KEYS.RECORDS, 'not an array')
  assert.deepEqual(repo.getAllRecords(), [])
  assert.deepEqual(repo.getRecordsByDay('2026-12-24'), [])
})

test('daily summary：统计字段、缓存、7 天补零升序', () => {
  const driver = createMemoryDriver()
  const repo = createRepository(createAdapter(driver))
  const today = localToday()
  assert.equal(repo.appendRecord(makeRecord(today, 'w0001', 'correct', 'new', 4200)), true)
  assert.equal(repo.appendRecord(makeRecord(today, 'w0002', 'correct', 'new', 3100)), true)
  assert.equal(repo.appendRecord(makeRecord(today, 'w0003', 'wrong', 'review', 2500)), true)
  assert.equal(repo.appendRecord(makeRecord(addDays(today, -2), 'w0004', 'wrong', 'review', 900)), true)

  const s = repo.getDailySummary(today)
  assert.deepEqual(Object.keys(s).sort(), [
    'accuracy', 'correctCount', 'dayKey', 'newCount',
    'reviewCount', 'totalCount', 'totalDurationMs', 'wrongCount'
  ])
  assert.deepEqual(s, {
    dayKey: today,
    totalCount: 3,
    correctCount: 2,
    wrongCount: 1,
    accuracy: 0.67,
    totalDurationMs: 9800,
    newCount: 2,
    reviewCount: 1
  })
  const cache = JSON.parse(driver.store.get(STORAGE_KEYS.SUMMARIES))
  assert.deepEqual(cache[today], s)

  const empty = repo.getDailySummary(addDays(today, -6))
  assert.deepEqual(empty, {
    dayKey: addDays(today, -6),
    totalCount: 0, correctCount: 0, wrongCount: 0,
    accuracy: 0, totalDurationMs: 0, newCount: 0, reviewCount: 0
  })

  const days = repo.getDailySummaries(7)
  assert.equal(days.length, 7)
  assert.deepEqual(days.map((d) => d.dayKey), Array.from({ length: 7 }, (_, i) => addDays(today, i - 6)))
  assert.deepEqual(days[6], s)
  assert.equal(days[4].totalCount, 1)
  assert.equal(days[4].totalDurationMs, 900)
  assert.equal(days[0].totalCount, 0)
  assert.deepEqual(repo.getDailySummaries(0), [])

  // 缓存损坏时仍能从 records 派生
  driver.store.set(STORAGE_KEYS.SUMMARIES, 'corrupt')
  assert.deepEqual(repo.getDailySummary(today), s)
})

test('settings / meta / clearAll', () => {
  const driver = createMemoryDriver()
  const repo = createRepository(createAdapter(driver))
  assert.deepEqual(repo.getSettings(), { cloudSyncEnabled: false })
  assert.equal(repo.setSettings({ cloudSyncEnabled: true, theme: 'warm' }), true)
  assert.deepEqual(repo.getSettings(), { cloudSyncEnabled: true, theme: 'warm' })
  assert.equal(repo.setSettings({ dailyGoal: 20 }), true)
  assert.deepEqual(repo.getSettings(), { cloudSyncEnabled: true, theme: 'warm', dailyGoal: 20 })
  assert.equal(repo.setSettings(null), false)

  assert.deepEqual(repo.getMeta(), {})
  assert.equal(repo.setMeta({ schemaVersion: 1 }), true)
  assert.equal(repo.setMeta({ lastSyncAt: null }), true)
  assert.deepEqual(repo.getMeta(), { schemaVersion: 1, lastSyncAt: null })

  repo.saveProgress({ wordId: 'w0001', stage: 1 })
  repo.appendRecord(makeRecord(localToday(), 'w0001', 'correct', 'new', 1000))
  repo.getDailySummary(localToday())

  assert.equal(repo.clearAll(), true)
  for (const key of Object.values(STORAGE_KEYS)) assert.equal(driver.store.has(key), false)
  assert.deepEqual(repo.getAllProgress(), {})
  assert.deepEqual(repo.getAllRecords(), [])
  assert.deepEqual(repo.getSettings(), { cloudSyncEnabled: false })
  assert.deepEqual(repo.getMeta(), {})

  driver.store.set(STORAGE_KEYS.SETTINGS, '{bad')
  driver.store.set(STORAGE_KEYS.META, '[]')
  assert.deepEqual(repo.getSettings(), { cloudSyncEnabled: false })
  assert.deepEqual(repo.getMeta(), {})
})

test('cloudSync：空/占位环境 ID 自动关闭，push/pull skipped 且绝不抛错，本地数据不受影响', async () => {
  assert.equal(CLOUD_ENV_ID, '')
  assert.equal(isCloudConfigured(), false)
  assert.equal(isCloudConfigured(''), false)
  for (const id of ['your-env-id', 'TODO', 'placeholder', '  ', 'change-me', 'xxx', 'dummy-env']) {
    assert.equal(isCloudConfigured(id), false)
    assert.equal(isPlaceholderCloudEnvId(id) || !String(id).trim(), true)
  }
  assert.equal(isCloudConfigured('env-8g2abcde1f9'), true)
  assert.equal(isCloudSyncAvailable(), false)
  assert.equal(getCloudConfig().available, false)
  assert.equal(getCloudConfig().envId, '')

  const driver = createMemoryDriver()
  const repo = createRepository(createAdapter(driver))
  assert.equal(repo.appendRecord(makeRecord(localToday(), 'w0001', 'correct', 'new', 1000)), true)

  setEnabled(false)
  assert.equal(isEnabled(), false)
  assert.equal(setEnabled(true), false)
  assert.deepEqual(await push(), { ok: true, skipped: 'disabled' })
  assert.deepEqual(await pull(), { ok: true, skipped: 'disabled' })
  assert.equal(repo.getAllRecords().length, 1)

  // 填入真实环境 ID 后，开关与预留 hook 才可用
  const configured = createCloudSync(repo, null, { envId: 'env-8g2abcde1f9' })
  assert.equal(configured.setEnabled(true), true)
  assert.equal(configured.isEnabled(), true)
  const p = await configured.push()
  const q = await configured.pull()
  assert.equal(p.ok, true)
  assert.equal(p.skipped, 'stub')
  assert.equal(q.ok, true)
  assert.equal(q.skipped, 'stub')
  assert.equal(repo.getAllRecords().length, 1)

  const faulty = createCloudSync({
    getSettings() { throw new Error('storage down') },
    setSettings() { throw new Error('storage down') }
  })
  assert.equal(faulty.isEnabled(), false)
  assert.equal(faulty.setEnabled(true), false)
  assert.deepEqual(await faulty.push(), { ok: true, skipped: 'disabled' })
  assert.deepEqual(await faulty.pull(), { ok: true, skipped: 'disabled' })

  // 云调用异常时静默返回，本地记录仍然完好
  const throwingHook = createCloudSync(
    repo,
    () => { throw new Error('sync boom') },
    { envId: 'env-8g2abcde1f9' }
  )
  assert.deepEqual(await throwingHook.push(), { ok: false, skipped: 'error' })
  assert.deepEqual(await throwingHook.pull(), { ok: false, skipped: 'error' })
  assert.equal(repo.getAllRecords().length, 1)
})

test('cloudSync：H5 端固定关闭云同步，localStorage 学习数据不受影响', async () => {
  const savedWin = Object.getOwnPropertyDescriptor(globalThis, 'window')
  const savedDoc = Object.getOwnPropertyDescriptor(globalThis, 'document')
  Object.defineProperty(globalThis, 'window', { configurable: true, value: {} })
  Object.defineProperty(globalThis, 'document', { configurable: true, value: {} })
  try {
    assert.equal(isH5Runtime(), true)
    assert.equal(isCloudSyncAvailable('env-8g2abcde1f9'), false)
    assert.equal(getCloudConfig().platform, 'h5')
    assert.equal(getCloudConfig().available, false)
    const repo = createRepository(createAdapter(createMemoryDriver()))
    const h5Sync = createCloudSync(repo, null, { envId: 'env-8g2abcde1f9' })
    assert.equal(h5Sync.setEnabled(true), false)
    assert.equal(h5Sync.isEnabled(), false)
    assert.deepEqual(await h5Sync.push(), { ok: true, skipped: 'disabled' })
    assert.deepEqual(await h5Sync.pull(), { ok: true, skipped: 'disabled' })
  } finally {
    if (savedWin) Object.defineProperty(globalThis, 'window', savedWin)
    else delete globalThis.window
    if (savedDoc) Object.defineProperty(globalThis, 'document', savedDoc)
    else delete globalThis.document
  }
})

test('持久化：重新创建仓储实例仍能读到既有记录（不清空、不自初始化空库）', () => {
  const driver = createMemoryDriver()
  const repo1 = createRepository(createAdapter(driver))
  assert.equal(repo1.appendRecord(makeRecord('2026-12-25', 'w0001', 'correct', 'new', 1200)), true)

  // 模拟切出页面 / 重启后重新初始化仓储：同一持久化存储，新实例必须读到旧数据
  const repo2 = createRepository(createAdapter(driver))
  assert.equal(repo2.getAllRecords().length, 1)
  assert.deepEqual(repo2.getRecordsByDay('2026-12-25').map((r) => r.wordId), ['w0001'])
  assert.equal(repo2.getDailySummary('2026-12-25').totalCount, 1)

  // 不覆盖存储：再次读取后数据与汇总缓存一致
  assert.equal(repo2.appendRecord(makeRecord('2026-12-25', 'w0002', 'wrong', 'new', 800)), true)
  assert.equal(repo2.getAllRecords().length, 2)
  assert.equal(repo2.getDailySummary('2026-12-25').totalCount, 2)
  assert.equal(repo2.getDailySummary('2026-12-24').totalCount, 0)
})

test('adapter：H5 无完整 uni 时回退 localStorage 驱动，读写删同键', () => {
  const store = new Map()
  const fakeLocal = {
    getItem: (k) => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => { store.set(k, String(v)) },
    removeItem: (k) => { store.delete(k) }
  }
  const savedUni = globalThis.uni
  const savedLocal = Object.getOwnPropertyDescriptor(globalThis, 'localStorage')
  globalThis.uni = {} // H5 空壳 uni（无 getStorageSync）
  Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: fakeLocal })
  try {
    assert.equal(setItem('ev_local_probe', '1'), true)
    assert.equal(store.get('ev_local_probe'), '1')
    assert.equal(getItem('ev_local_probe'), '1')
    assert.equal(removeItem('ev_local_probe'), true)
    assert.equal(getItem('ev_local_probe'), null)
  } finally {
    if (savedUni === undefined) delete globalThis.uni
    else globalThis.uni = savedUni
    if (savedLocal) Object.defineProperty(globalThis, 'localStorage', savedLocal)
    else delete globalThis.localStorage
  }
})
