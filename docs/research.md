# docs/research.md — 调研索引与汇总

> 本文件是「调研与 UI 参考」模块的**索引入口**，汇总 `docs/research/learning-methods.md` 的三种学习方法对比结论与落地取舍。
> 完整原文见：[`docs/research/learning-methods.md`](./research/learning-methods.md)；UI 参考见 [`docs/ui-references/README.md`](./ui-references/README.md) 与 [`docs/ui-references/notes.md`](./ui-references/notes.md)。
> 调研只作设计依据，不改动 `spec.md` 已冻结的数据契约与接口。

## 1. 调研范围与评价口径

围绕「一眼舒服的极简清爽风 + 手机碎片时间 + 词汇核心闭环」的产品定位，选取三种最常见的英语词汇学习方法，统一按 **原理 / 认知或实证依据 / 优缺点 / 对本项目的落地建议** 四个维度对比。评价标准只有一条：**能否在「今日新词 → 复习旧词 → 结算反馈」闭环里被稳定、低成本地执行**。

## 2. 三种方法对比结论（摘自 learning-methods.md）

| 维度 | (a) 间隔重复 SRS | (b) 词根词缀与语义场 | (c) 语境例句 + 主动回忆 / 自测 |
|---|---|---|---|
| 核心原理 | 按 1/2/4/7/15 天阶梯在「即将遗忘」临界点主动提取；答错归零、次日重现 | 用有限构词成分拆解派生词；或按语义场聚类记忆 | 用自然例句建立可迁移语境，先自测再揭晓释义 |
| 主要依据 | 艾宾浩斯遗忘曲线（1885）；Cepeda et al. (2006) 间隔效应；Roediger & Karpicke (2006) 测试效应 | Nagy et al. (2006) 形态意识；Tinkham (1993) 语义聚类可能产生干扰；存在假词根风险 | Nation (2001)、Webb (2007) 语境化输入；测试效应；精细加工提问 |
| 优点 | 调度确定、可纯函数实现、零平台依赖；用最少复习次数覆盖长期保持；结果可量化 | 对中高级派生词有解码与猜词价值；可作释义组织方式 | 词义可迁移、避免「只认中文不会用」；直接复用冻结字段 `example` / `meaning`，零新增契约 |
| 缺点 / 风险 | 只管「何时再见」不保证首次编码质量；固定阶梯不贴合个体差异 | 编词根成本高、易误导；语义场成组学习有干扰效应；单独开页会变成旁路功能 | 例句需人工筛选；过长会挤占手机屏幕；单靠语境无法控制复习时点 |
| 在本项目的角色 | **调度骨架**：今日新词 / 待复习、阶梯间隔、答错次日重现 | **释义内容润色**：仅在 `Word.meaning` 中少量体现清晰构词 | **编码与提取方式**：单词卡「先自测后揭晓」+ 浅底例句块 |
| 是否独立开功能 | ✅ 是（核心引擎 `src/engine/srs.js`） | ❌ 否（不新增字段、不建词根专题 / 语义场分组页） | ✅ 是（核心学习页 `src/pages/study`，复用冻结字段） |

## 3. 结论：一条闭环，不做三条产品线

> **用 SRS 定节奏，用语境例句 + 主动回忆定质量，用词根词缀润释义。**

三点理由：

1. **互补而非叠加**：SRS 解决「何时复习」，语境例句 + 主动回忆解决「如何编码与提取」，两者共同覆盖「记得住」与「用得出」，且都落在 `今日新词 → 复习旧词 → 结算反馈` 的同一条数据流上（`spec.md` §4.4–4.8）。只有 SRS 会退化为机械闪卡，只有例句则复习时点失控。
2. **证据强度与风险不对称**：间隔效应与测试效应复现稳健；语义场成组学习存在干扰效应的反面证据，词根推断存在假词根风险，做成独立功能收益不确定，还会增加误学概率。
3. **契合「不堆功能」红线**（`agent.md` §3）：核心闭环只把一件事做扎实；统计、记录明细为闭环配套。不为词根词缀 / 语义场另开旁路学习路径与额外数据契约。

## 4. 结论到实现的映射

| 调研结论 | 落地位置 | 冻结依据 |
|---|---|---|
| SRS 固定阶梯 1/2/4/7/15、答错次日重现 | `src/engine/srs.js`（`INTERVALS`、`nextProgress`、`isDue`） | `spec.md` §4.3 |
| 会话计划：复习优先 + 新词，截断 `maxReview=20 / maxNew=10` | `src/engine/session.js`（`planSession`） | `spec.md` §4.8 |
| 单词卡先呈现词 / 音标 / 例句，再展开释义自测 | `src/components/WordCard.vue`、`src/pages/study/study.vue` | `spec.md` §4.1、`ui-spec.md` §4 |
| 例句与中文翻译随记录一并呈现，不另起埋点 | `StudyRecord.content`、`src/pages/records/records.vue` | `spec.md` §4.4 |
| 词根词缀只影响释义撰写，不新增字段 | `src/data/vocab.json`（`meaning` 字段） | `spec.md` §4.1 |
| 结算页明确提示答错词「明日重现」 | `src/pages/result/result.vue` | `ui-spec.md` §6 |

## 5. 支撑单测

- `scripts/test-engine.mjs`：6 组测试覆盖 `INTERVALS` 与日期工具、`isDue`、1/2/4/7/15 阶梯与 `stage` 封顶、答错次日重现、`planSession` 排序与截断、`settleSession` 字段与记录生成。
- 运行：`node --test scripts/test-engine.mjs scripts/test-storage.mjs`（共 16 组，全通过）。

## 6. 关联 UI 参考

- 三个公开产品拆解：Duolingo（纯文本，`docs/ui-references/ref-1-duolingo.md` + 线框 SVG）、AnkiDroid（`ref-2-ankidroid.md` + 线框 SVG）、不背单词（`ref-3-bbdc.md` + 线框 SVG）。
- 三张视觉参考图（仅存 `docs/ui-references/ref1.png`、`ref2.png`、`ref3.png`，不进小程序包）：借图点说明见 `docs/ui-references/notes.md`。
- 调研结论与 UI 落地的共同约束：`ui-spec.md`（双主题令牌、排版、组件、图表）与 `agent.md` §3「不堆功能」。

## 7. 参考来源（可查）

完整文献列表见 `docs/research/learning-methods.md` 末尾「参考来源」一节（Ebbinghaus 1885；Cepeda et al. 2006；Roediger & Karpicke 2006；Karpicke & Roediger 2008；Nation 2001；Webb 2007；Nagy et al. 2006；Jenkins & Russell 1952；Tinkham 1993；AnkiDroid 用户手册；不背单词官网）。
