# spec.md — 功能规格与冻结数据契约

> 本文件是项目唯一事实来源（Single Source of Truth）。标记「已冻结」的契约，所有分支必须严格遵守；如需变更，先提方案并更新本文件版本号。

版本：`v1.1.0`（更名「词落屿」+ 冰蓝主题换肤，数据契约不变）　日期：2026-12-25

---

## 1. 项目定位

英语学习微信小程序（词汇类），正式名称「词落屿 · Words on the Isle」，氛围句 `Words beneath the surface.` /「每一个单词，都藏着一座冰山」，Windows + uni-app(Vue3 + Vite) 单仓，同时编译微信小程序与 H5 公开部署。风格：双主题玻璃风（浅色「通透玻璃风」+ 深色「深夜冰湖」，详见 `ui-spec.md`）。数据契约与业务逻辑自 v1.0.0 冻结，历次更名与换肤均未改动。

## 2. 需求映射（硬性要求 → 落地）

| 编号 | 硬性要求 | 落地模块 |
|---|---|---|
| R1 | 手机可访问双入口：小程序体验版 + 公开 H5 网址 | M5，`dev:h5` / `build:mp-weixin` + 发布为应用 |
| R2 | 真实学习记录：明细 + 统计页，字段含时间、学习内容、结果、耗时，可按天回看 | M3 `repository.js` + M4 `pages/records`、`pages/stats` |
| R3 | 独立 JSON 词库 300+ 条，含音标、释义、例句 | M2 `data/vocab.json` + `scripts/validate-vocab.mjs` |
| R4 | 学习闭环：今日新词 → 复习旧词 → 结算反馈 | M2 `engine/session.js` + M4 `pages/index|study|result` |
| R5 | 间隔重复 1/2/4/7/15 天，答错次日重现 | M2 `engine/srs.js` |
| R6 | 持久化：本地存储独立可靠，云同步可选降级 | M3 `storage/adapter|repository|cloudSync` |
| R7 | 加分全做 | M0/M5 + `docs/research`、`docs/ui-references` |

## 3. 目录与模块契约

```
agent.md  spec.md  ui-spec.md  state.md
docs/research/        # 3 种学习方法调研
docs/ui-references/   # 3 个 UI 参考 + 拆解
src/
  data/vocab.json, index.js          # M2 词库
  engine/srs.js, session.js          # M2 纯逻辑（零平台依赖）
  storage/adapter.js, repository.js, cloudSync.js  # M3
  components/                        # M4 极简组件
  pages/index|study|result|records|stats|profile   # M4
  styles/tokens.css                  # M1 设计令牌
  utils/                             # 日期/格式化/条件编译
cloudfunctions/                      # 精简为可选云同步（首版不打通）
scripts/validate-vocab.mjs           # M2 词库校验
```
模块依赖：M0 → {M1, M2, M3} → M4 → M5。M1 与 M2 零文件重叠，可完全并行。

---

## 4. 已冻结数据契约

### 4.1 Word（词库条目，`src/data/vocab.json`）

数组元素结构，字段与类型固定：

```json
{
  "id": "w0001",
  "word": "abandon",
  "phonetic": "/əˈbændən/",
  "meaning": "v. 放弃；抛弃",
  "example": "He abandoned the plan at last.",
  "exampleZh": "他最终放弃了这项计划。",
  "level": "cet4"
}
```

| 字段 | 类型 | 约束 |
|---|---|---|
| `id` | string | `w` + 4 位序号，全局唯一，如 `w0001` |
| `word` | string | 英文单词，小写，唯一 |
| `phonetic` | string | 含 `/` 的国际音标，非空 |
| `meaning` | string | 中文释义含词性，非空 |
| `example` | string | 英文例句，非空 |
| `exampleZh` | string | 英文例句的中文翻译，非空且含汉字 |
| `level` | string | 枚举 `"cet4" \| "gaokao" \| "core"` |

校验规则（`scripts/validate-vocab.mjs`）：总数 ≥ 300；`id`/`word` 唯一；7 字段齐全且非空；`exampleZh` 含汉字；`level` 在枚举内；音标以 `/` 开头结尾。

> 注（Wave 7）：当前 331 条词库 `level` 已全部统一为 `"cet4"`（英语四级 CET-4），「我的」页与学习页只显示 CET-4，不再混合高考/核心高频分类；枚举定义与校验脚本保持不变以兼容后续扩展，SRS 逻辑不依赖 `level`。
> 注（Wave 12）：331 条词条全部补齐 `exampleZh` 例句中文翻译，首页示例卡、学习页 3D 翻卡在英文例句下方以更小更浅的次要文字展示；SRS/存储/统计逻辑与单测未改。

### 4.2 WordProgress（词进度）

```js
{
  wordId: "w0001",
  stage: 0,                       // 0..5，已连续答对次数（封顶 5）
  dueDate: "2026-12-25",          // YYYY-MM-DD，本地日期
  wrongCount: 0,
  reviewCount: 0,
  lastResult: "correct",          // "correct" | "wrong"
  lastStudiedAt: "2026-12-24T23:30:00+08:00",
  introducedAt: "2026-12-24T23:30:00+08:00"
}
```

### 4.3 SRS 间隔重复算法（已冻结）

- 间隔阶梯常量：`INTERVALS = [1, 2, 4, 7, 15]`（单位：天）。
- **新词**（无 progress）答对：`stage = 1`，`dueDate = today + 1`。
- **复习答对**：`stage = min(stage + 1, 5)`，`interval = INTERVALS[min(stage, 4)]`（用答对前的 stage 取间隔），`dueDate = today + interval`。
  - 即正确次数序列对应间隔：1→1天、2→2天、3→4天、4→7天、5→15天，之后维持 15 天。
- **答错**（新词或复习词一律）：`stage = 0`，`dueDate = today + 1`（**次日重现**），`wrongCount += 1`。
- 到期判定：`dueDate <= today` 为待复习；`reviewCount` 每次复习 +1。
- 日期一律按本地日历日 `YYYY-MM-DD` 计算，不使用 UTC 直接切日，避免跨时区偏差。

### 4.4 StudyRecord（学习记录明细，已冻结）

字段覆盖硬性要求「时间、学习内容、结果、耗时」：

```js
{
  id: "r_20261224_233000_ab12",
  timestamp: "2026-12-24T23:30:00+08:00",  // 时间（ISO 本地时间）
  dayKey: "2026-12-24",                    // 按天回看索引
  mode: "new",                             // "new" | "review"
  wordId: "w0001",
  word: "abandon",
  content: "abandon /əˈbændən/ v. 放弃；抛弃", // 学习内容（可读文本）
  result: "correct",                       // 结果："correct" | "wrong"
  durationMs: 4200                         // 耗时（毫秒）
}
```

### 4.5 StudySession（一次会话结算，已冻结）

```js
{
  id: "s_20261224_233000",
  startedAt: "2026-12-24T23:20:00+08:00",
  finishedAt: "2026-12-24T23:30:00+08:00",
  durationMs: 600000,
  newCount: 5, reviewCount: 8,
  correctCount: 11, wrongCount: 2,
  accuracy: 0.85,
  records: [StudyRecord]
}
```

### 4.6 DailySummary（每日汇总，可由 records 派生并缓存，已冻结）

```js
{
  dayKey: "2026-12-24",
  totalCount: 13, correctCount: 11, wrongCount: 2,
  accuracy: 0.85, totalDurationMs: 600000,
  newCount: 5, reviewCount: 8
}
```

### 4.7 Storage 键与接口（已冻结）

`STORAGE_KEYS`：`progress` / `records` / `summaries` / `settings` / `meta`（统一前缀 `ev_`）。

```js
// storage/adapter.js —— 双端一致同步封装
export const STORAGE_KEYS = { PROGRESS:'ev_progress', RECORDS:'ev_records', SUMMARIES:'ev_summaries', SETTINGS:'ev_settings', META:'ev_meta' }
export function getItem(key, defaultValue = null)  // uni.getStorageSync，异常回 defaultValue
export function setItem(key, value)                 // uni.setStorageSync，返回 boolean
export function removeItem(key)

// storage/repository.js —— 业务仓储
getProgress(wordId) | getAllProgress() | saveProgress(progress)
appendRecord(record) | getRecordsByDay(dayKey) | getAllRecords() | getRecordsRange(startDay, endDay)
getDailySummary(dayKey) | getDailySummaries(days = 7)
getSettings() | setSettings(partial) | getMeta() | setMeta(partial) | clearAll()

// storage/cloudSync.js —— 可选开关 + 预留接口（首版不打通）
isEnabled() -> false | setEnabled(bool)
async push() -> { ok:true, skipped:'disabled' }  // 任何异常静默降级，不抛出
async pull() -> { ok:true, skipped:'disabled' }
```

### 4.8 Engine 接口（已冻结）

```js
// engine/srs.js
export const INTERVALS = [1, 2, 4, 7, 15]
export function addDays(dayKey, n) -> 'YYYY-MM-DD'
export function localToday() -> 'YYYY-MM-DD'
export function isDue(progress, today) -> boolean
export function nextProgress(progressOrNull, result, today) -> WordProgress

// engine/session.js
export function planSession({ vocab, progressMap, today, maxNew = 10, maxReview = 20 })
  -> { newWords: Word[], reviewWords: Word[] }
export function settleSession({ planned, answers, startedAt, finishedAt })
  -> { session: StudySession, updatedProgress: WordProgress[], records: StudyRecord[] }
// answers: { [wordId]: { result: 'correct'|'wrong', durationMs: number } }
```

调度顺序：`planSession` 先取 `dueDate <= today` 的复习词（按 dueDate 升序，越久未复习越靠前），再取从未出现的新词（按词库顺序），分别截断到 `maxReview` / `maxNew`。

### 4.9 页面路由（已冻结，`src/pages.json`）

| 路径 | 用途 |
|---|---|
| `pages/index/index` | 今日学习入口：今日新词数、待复习数、连续天数、开始学习按钮 |
| `pages/study/study` | 答题练习：新词 → 复习词顺序作答，逐词计时 |
| `pages/result/result` | 结算反馈：正确率、总耗时、答错词次日重现提示 |
| `pages/records/records` | 记录明细：日期选择，按天列出时间/内容/结果/耗时 |
| `pages/stats/stats` | 统计：近 7 天柱状图 + 热力图 + 累计数据 |
| `pages/profile/profile` | 词库信息、云同步开关（默认关）、数据管理 |

TabBar：`今日学习` / `记录` / `统计` / `我的`。

---

## 5. 编译与双入口约定（已冻结）

| 命令 | 输出目录 |
|---|---|
| `npm run dev:mp-weixin` | `dist/dev/mp-weixin` |
| `npm run build:mp-weixin` | `dist/build/mp-weixin` |
| `npm run dev:h5` / `npm run build:h5` | `dist/dev/h5` / `dist/build/h5` |

- `vite.config.js`：`base: './'`（相对路径，兼容「发布为应用」与 GitHub Pages 等静态托管）。
- `project.config.json`：`miniprogramRoot` 指向 `dist/dev/mp-weixin/`（开发）或 `dist/build/mp-weixin/`（上传体验版），`cloudfunctionRoot: "cloudfunctions/"`；`appid` 沿用模板已有的 `wx4cbfcac5315dc680`（公开标识，非密钥）。
- `.gitignore`：`node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`cloudfunctions/*/node_modules/`。
- H5 主入口：优先「发布为应用」生成公开链接；因本地存储按设备隔离，双端数据各自独立（首版不强制跨端同步）。

## 6. 版本记录

| 版本 | 日期 | 说明 |
|---|---|---|
| v1.0.0 | 2026-12-24 | Wave 0 冻结全部数据契约、接口、路由与编译约定 |
| v1.1.0 | 2026-12-25 | 更名「词落屿」+ 冰蓝主题换肤 + tabBar 图标 + 动效；数据契约与业务逻辑未变 |
| v1.2.0 | 2026-12-25 | 按参考图严格还原双主题首页 + 修复 tabBar 裂图/重复标题/今日记录卡 + 词库统一 CET-4 331 条；数据契约与 SRS 未变 |
