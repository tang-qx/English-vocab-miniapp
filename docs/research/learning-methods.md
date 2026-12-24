# 英语词汇学习方法调研

> 本文档为「调研与 UI 参考」模块产出，仅作设计依据，不修改 `spec.md` 已冻结的任何数据契约与接口。
> 对照文档：`spec.md` §4.1（Word）、§4.3（SRS）、§4.8（Engine）、`agent.md` §3（不堆功能）。

## 调研范围与评价口径

围绕「一眼舒服的极简清爽风 + 手机碎片时间 + 词汇核心闭环」这一产品定位，选取三种最常见的英语词汇学习方法，统一按 **原理 / 认知或实证依据 / 优缺点 / 对本项目的落地建议** 四个维度拆解。评价时不追求"理论最全"，只判断「能否在 `今日新词 → 复习旧词 → 结算反馈` 闭环里被稳定、低成本地执行」。

---

## (a) 间隔重复（SRS，1/2/4/7/15 天 + 答错次日重现）

### 原理

遗忘不是线性衰减，而是先快后慢。相邻两次复习之间插入逐步拉长的间隔，在「即将遗忘但尚未完全遗忘」的临界点主动提取一次，即可把记忆痕迹反复加固，用最少的复习次数换取最长的保持期。答错意味着该词尚未形成稳定表征，间隔归零、次日重新进入，避免错误间隔把生词"放跑"。

本项目采用固定阶梯 `INTERVALS = [1, 2, 4, 7, 15]`（`spec.md` §4.3）：新词答对 → `stage=1`、`dueDate=today+1`；复习答对 → `stage=min(stage+1,5)` 并用答对前 stage 取间隔（1→1 天、2→2 天、3→4 天、4→7 天、5→15 天，封顶 15 天）；任何答错 → `stage=0`、`dueDate=today+1`（次日重现）、`wrongCount += 1`。到期判定 `dueDate <= today`，按本地日历日 `YYYY-MM-DD` 计算，规避跨时区切日偏差。

### 认知或实证依据

- **艾宾浩斯遗忘曲线**（Ebbinghaus, 1885，《Über das Gedächtnis》）：首次系统量化"保存量随时间呈指数式下降"，为"及时复习 + 逐步拉长间隔"提供原始依据。
- **间隔效应（spacing effect）**：Cepeda, Pashler, Vul, Wixted & Rohrer (2006) 在 *Psychological Bulletin* 的定量综述（多项言语回忆实验的元分析）表明，分散练习相对于集中练习在长期保持上具有稳定且显著的优势，且最优间隔随目标保持时长增长。
- **提取练习 / 测试效应**：Roediger & Karpicke (2006, *Psychological Science*) 与 Karpicke & Roediger (2008, *JEP: Learning, Memory, and Cognition*) 证明「主动回忆一次」比「重复再看一遍」更能提升长期保持；SRS 的每次到期复习本质上就是一次延迟提取。
- **工程实践验证**：SuperMemo 的 SM-2（Wozniak）与 Anki 的 FSRS 等调度器均是上述原理的工程化；AnkiDroid 用户手册（https://ankidroid.org/docs/manual-zh-CN.html）明确以"根据回答自动拉长间隔、无需自己记日程"描述 SRS 价值。

### 优缺点

| 优点 | 缺点 |
|---|---|
| 调度完全确定、可纯函数实现，零平台依赖（`srs.js`），易于单测 | 只管"何时再见"，不保证"第一次记得住"；初始编码质量依赖词条释义与例句 |
| 用最少复习次数覆盖长期保持，契合碎片时间 | 连续答错会导致同词次日反复出现，需靠 `maxNew/maxReview` 截断防止积压雪崩 |
| 结果可量化：`stage`、`dueDate`、`wrongCount`、`accuracy` 天然支撑统计页与记录明细 | 纯机械闪卡易造成"认得中文释义、不会用"，须配合语境例句缓解 |
| 用户心智简单："今天该复习几个"一目了然，无需额外配置 | 固定阶梯不如自适应算法贴合个体差异，但胜在透明、可解释、不黑箱 |

### 对本项目的落地建议

1. **直接采用已冻结的 §4.3 算法**，不引入 FSRS/SM-2 等自适应模型，避免扩大契约与配置项（呼应 `agent.md` §3「不堆功能」）。
2. `planSession`（§4.8）按 `dueDate <= today` 升序取复习词，再取新词并分别截断 `maxReview=20 / maxNew=10`；这是防止答错次日重现造成队列膨胀的关键闸门，实现时不要改变顺序。
3. 「答错次日重现」要在结算页明确提示（ui-spec.md §5「结算反馈」），让用户理解为何明天还会见到它，而不是误以为系统出错。
4. 每张卡片的"认识 / 不认识"直接对应 `result: 'correct' | 'wrong'`，逐词计时写入 `StudyRecord.durationMs`，使 SRS 与 R2 学习记录共享同一条数据流，不另起一套埋点。

---

## (b) 词根词缀与语义场记忆

### 原理

英语词汇中相当比例由「词根 + 前缀 + 后缀」组合构成（如 `un-` 表否定、`-tion` 表名词、`spect` 表"看"）。掌握有限数量的构词成分，即可对陌生词做结构化拆解与合理猜测，把"逐个死记"变成"按族归类"。语义场记忆则进一步把同主题词（如 emotion / travel / academic）聚到一起，借助概念网络与相邻激活提高提取线索的丰富度。

### 认知或实证依据

- **形态意识（morphological awareness）**：Nagy, Berninger & Abbott (2006, *Journal of Educational Psychology*) 等研究显示，形态意识与阅读及词汇习得显著相关；Carlisle (1995) 也报告了派生词形态解析能力与阅读理解的关系。这支持"词根词缀作为理解释义的辅助框架"。
- **语义场/聚类的反面证据**：Jenkins & Russell (1952) 关于联想聚类的经典实验，以及 Tinkham (1993, *System*) 对二语词汇"语义分组列表"的研究发现，**把语义高度相近的词成组学习反而可能降低回忆率**，原因是同义/近义项之间产生相互干扰（interference），并且会制造"我好像已经会了"的熟悉感错觉。
- **适用边界**：英语词库包含大量历史借词（法语、拉丁语、希腊语）与语义漂移，词源推断常出现"看似合理实则错误"的假词根（folk etymology）；对高频基础词（如 `abandon`, `get`, `make`）收益尤其有限。

### 优缺点

| 优点 | 缺点 |
|---|---|
| 对中高级派生词（尤其 CET-4/6 学术词）有显著解码与猜词价值 | 编词根、词源数据成本高，且易出现假词根误导 |
| 可作为释义的组织方式，让 `meaning` 更有结构感 | 语义场成组学习在实证上可能引发干扰，不宜做成默认学习序列 |
| 帮用户建立"词族"直觉，提升自主扩展词汇的能力 | 单独做「词根专题 / 语义场分类」页面会引入旁路功能，违背不堆功能红线 |

### 对本项目的落地建议

1. **只作为词条释义的组织参考，不单独堆功能**：在 `Word.meaning`（§4.1，冻结字段）的中文释义撰写中，对确有清晰构词的词可带上简明构词提示（如 `v. 放弃；抛弃 (a-+bandon 约束→放开)`），但**不改 Word 结构、不新增词根字段**，避免触碰冻结契约。
2. **不建语义场分组学习模式**：依据 Tinkham 等干扰效应证据与 `agent.md` §3，不为"按主题背词""词根闯关"另开页面或学习路径；`planSession` 保持"到期复习优先 + 词库顺序新词"（§4.8）的单一路线。
3. 词库内容层面，若后续扩充 300+ 条时按词族适度搭配例句选词，可让 `example` 更具辨析度，但这是**内容编辑策略**而非产品功能。
4. 结论：它是"释义质量"加分项，不是"闭环功能"项。

---

## (c) 语境例句 + 主动回忆/自测

### 原理

单词的意义、搭配与语域只有在句子中才完整。将目标词放入自然例句，借助上下文语义、句法位置与情感色调建立"可迁移"的表征，而非孤立的英汉对照。随后遮住答案、由自己从记忆中提取释义（主动回忆/自测），并依据提取成败即时反馈，把"看得懂"转化为"想得起、用得出"。

### 认知或实证依据

- **语境与精加工**：Nation (2001, *Learning Vocabulary in Another Language*) 与 Schmitt (2010) 强调语境化输入与"初次遇见—多次不同语境复现"对词汇深度习得的作用；Webb (2007, *System*) 的实验显示，在信息完整的语境句中学习词语（尤其配合一定加工）对词义与用法的保持优于孤立词对。
- **主动回忆 / 测试效应**：同 (a) 中 Roediger & Karpicke (2006)、Karpicke & Roediger (2008) 的证据——**提取本身即是学习事件**，自测比被动重读更有效；"显示释义 → 判断认识/不认识"正是低成本的自测形式。
- **精细加工提问（elaborative interrogation）**：Pressley 等 (1987) 的研究表明，对"为什么这个词在此处是这个词"做简短解释，有助于把新词挂接到既有知识；一条好例句恰好提供了这种"为什么"的锚点。
- **产品侧印证**：不背单词官网（http://bbdc.cn）以"海量原声例句……选自影视和新闻等真实语境，帮你吃透词义和用法""单词不用背，融入语境自然会"作为核心卖点，反映语境例句在中文背词产品中的公认价值。

### 优缺点

| 优点 | 缺点 |
|---|---|
| 让词义可迁移，避免"只认中文、不会搭配" | 例句需人工筛选/撰写，质量参差会拖累体验 |
| 与主动回忆天然契合：先显示 `word` + `example`，再展开 `meaning` 自测 | 例句过长会挤占手机屏幕、拉长单卡耗时 |
| 直接复用冻结字段 `Word.example` / `Word.meaning`（§4.1），零新增契约 | 单靠语境记忆难以精确控制复习时点，仍需 SRS 调度 |

### 对本项目的落地建议

1. **学习页单词卡采用「词 → 音标 → 例句 → 显示释义 → 认识/不认识」顺序**：`word` 28px、音标 12px `--text-secondary`、例句放 `--bg-tint-soft` 浅底、释义卡片展开，严格对齐 ui-spec.md §3「单词卡」；先自测再揭晓，落实主动回忆。
2. **例句保持一句、短而自足**：`Word.example` 控制在能独立暗示词义的长度，不引入多句段落、不引入图片/音频/跟读，符合"极简清爽 + 不堆功能"。
3. 例句在记录明细中随 `content` 字段一并呈现可读性文本（§4.4 `content: "abandon /əˈbændən/ v. 放弃；抛弃"` 的最小口径），不额外扩字段。
4. 与 SRS 分工：**语境例句负责"记得牢、用得上"，SRS 负责"在正确的时间再见"**，二者在 `StudySession` 中合流为同一条闭环。

---

## 结论：为什么主闭环以「SRS + 语境例句」为核心，词根词缀仅作释义组织参考

| 方法 | 在闭环中的角色 | 是否独立开功能 |
|---|---|---|
| (a) 间隔重复 SRS | **调度骨架**：决定今日新词/待复习、间隔阶梯、答错次日重现 | 是（核心引擎 `engine/srs.js`，已冻结） |
| (c) 语境例句 + 主动回忆 | **编码与提取方式**：单词卡先自测后揭晓、例句提供可迁移语境 | 是（核心学习页 `pages/study`，复用冻结字段） |
| (b) 词根词缀与语义场 | **释义内容润色**：仅在 `Word.meaning` 中少量体现清晰构词 | 否（不新增字段、不建专题/分组页） |

三点理由：

1. **互补而非叠加**：SRS 解决"何时复习"，语境例句 + 主动回忆解决"如何编码与提取"，两者恰好覆盖"记得住"和"用得出"，且都落在 `今日新词 → 复习旧词 → 结算反馈` 的同一条数据流上（§4.4-4.8）。缺失任一方，闭环都会退化：只有 SRS 变机械闪卡，只有例句则复习时点失控。
2. **证据强度与风险不对称**：间隔效应与测试效应是认知心理学中复现最稳健的效应之一；而语义场成组学习存在干扰效应的反面证据、词根推断存在假词根风险，把后者做成独立功能既收益不确定，又会增加误学概率。
3. **契合 `spec.md` / `agent.md` 的「不堆功能」红线**：核心闭环只把一件事做扎实；统计、记录明细是闭环配套。若再为词根词缀单开"词根专题 / 语义场地图 / 词族闯关"，就会引入旁路学习路径与额外数据契约，稀释"一眼舒服的极简清爽风"，也违背 `agent.md` §3 明确禁止的旁路功能。因此词根词缀定位为**词条释义的组织参考**，用于提升 `meaning` 的可解性，而不作为独立功能堆叠。

> 一句话落地：**用 SRS 定节奏，用语境例句 + 主动回忆定质量，用词根词缀润释义——一条闭环，不做三条产品线。**

---

## 参考来源（可查）

- Ebbinghaus, H. (1885). *Über das Gedächtnis*.（遗忘曲线）
- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., & Rohrer, D. (2006). Distributed practice in verbal recall tasks: A review and quantitative synthesis. *Psychological Bulletin*, 132(3), 354–380.
- Roediger, H. L., & Karpicke, J. D. (2006). Test-enhanced learning: Taking memory tests improves long-term retention. *Psychological Science*, 17(3), 249–255.
- Karpicke, J. D., & Roediger, H. L. (2008). Repeated retrieval during learning is the key to long-term retention. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 34(2), 151–162.
- Nation, I. S. P. (2001). *Learning Vocabulary in Another Language*. Cambridge University Press.
- Webb, S. (2007). Learning word pairs and word-in-context sentences. *System*, 35(1), 51–65.
- Nagy, W., Berninger, V., & Abbott, R. (2006). Contributions of morphology beyond phonology to literacy outcomes of upper elementary and middle-school students. *Journal of Educational Psychology*, 98(1), 134–147.
- Jenkins, J. J., & Russell, W. A. (1952). Associative clustering during recall. *Journal of Abnormal and Social Psychology*, 47(3), 818–821.
- Tinkham, T. (1993). The effects of semantic clustering on the learning of second language vocabulary. *System*, 21(3), 371–380.
- AnkiDroid 用户手册（SRS 调度说明）：https://ankidroid.org/docs/manual-zh-CN.html
- 不背单词官网（语境例句与记忆算法）：http://bbdc.cn
