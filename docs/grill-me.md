# docs/grill-me.md — 需求澄清问答记录

> 用途：记录项目推进中「不确定事项 → 方案权衡 → 用户确认」的问答，便于验收时回溯「为什么这样做」。每条包含结论与落地证据。
> 规则来源：`agent.md` §5「遇到架构、契约、托管方式等不确定项：先列方案与权衡 → 等用户确认 → 再执行」。

| # | 时间 / 阶段 | 问题 | 候选方案与权衡 | 确认结论 | 落地证据 |
|---|---|---|---|---|---|
| 1 | Wave 0 立项 | 双入口形态怎么定？ | ① 只做小程序；② 只做 H5；③ 微信小程序 + 公开 H5 双入口 | ③ 双入口：微信小程序（体验版）+ 公开 H5 网址，H5 优先「发布为应用」并设 `base: './'` 兼容静态托管 | `spec.md` R1/§5、`README.md`、`state.md` §1 |
| 2 | Wave 0 立项 | 技术栈选原生小程序还是跨端框架？ | ① 原生 `miniprogram/` 模板；② uni-app(Vue3 + Vite) 单仓 | ② 单仓编译双端；迁移完成后删除旧原生模板，只保留 `dist/*/mp-weixin` 产物 | `spec.md` §1/§3/§5、`agent.md` §3、Wave 3 迁移提交 `80c2168` |
| 3 | Wave 0 立项 | 词库范围与数量？ | ① 300 条混合高考/核心/四级；② 统一 CET-4 331 条 | 先以 331 条 CET-4 词库落地（7 字段含 `exampleZh`），Wave 7 起 `level` 全部统一为 `cet4` 并只显示 CET-4 | `src/data/vocab.json`、`spec.md` §4.1 注、`scripts/validate-vocab.mjs` |
| 4 | Wave 0 调研 | 三种学习方法（SRS / 词根词缀语义场 / 语境例句+主动回忆）如何取舍？ | ① 三套都做成独立功能；② 只做 SRS；③ SRS + 语境例句为主，词根仅润释义 | ③ 结论「用 SRS 定节奏，用语境例句+主动回忆定质量，用词根词缀润释义」，词根不单开页面、不新增字段 | `docs/research/learning-methods.md`、`docs/research.md` |
| 5 | Wave 0 契约 | SRS 间隔采用固定阶梯还是自适应算法（FSRS/SM-2）？ | ① 自适应算法（参数多、黑箱）；② 固定 1/2/4/7/15 阶梯 + 答错次日重现 | ② 固定阶梯，纯函数、可单测、可解释；不引入 FSRS/参数面板 | `spec.md` §4.3、`src/engine/srs.js`、`scripts/test-engine.mjs` |
| 6 | Wave 0 契约 | 云同步是否首版打通？ | ① 直接接云开发；② 只做本地存储；③ 本地优先 + 云同步预留开关默认关 | ③ 本地独立可靠，云同步默认关闭、接口返回 skipped、异常静默降级；`cloudfunctions/syncData` 仅占位 | `spec.md` §4.7、`src/storage/cloudSync.js`、`cloudfunctions/syncData/`、`scripts/test-storage.mjs` |
| 7 | Wave 0 契约 | H5 与小程序数据是否强制互通？ | ① 强制跨端同步；② 各自本地存储、首版不强制同步 | ② 本地存储按设备隔离，两端数据各自独立，云同步预留但不作验收阻塞项 | `spec.md` §5、`state.md` §8 |
| 8 | Wave 4 品牌 | 产品名与视觉方向？ | ① 保留模板名/泛用学习风；② 更名「词落屿」+ 冰蓝双主题玻璃风 | ② 正式名称「词落屿 / Words on the Isle」，氛围句 `Words beneath the surface.` /「每一个单词，都藏着一座冰山」；浅色「通透玻璃风」、深色「深夜冰湖」 | `spec.md` v1.1.0、`ui-spec.md`、`src/styles/tokens.css` |
| 9 | Wave 5–6 素材 | 圆形冰山封面怎么用？ | ① 只做 CSS 占位；② 用图1 圆形冰山 `WORDS` 作正式封面 | ② 图1 保存为 `src/static/isle-icon.jpg`，首页顶部圆形封面直接引用；参考原图仍只归档 `docs/ui-references/` | `src/pages/index/index.vue`、`ui-spec.md` §6/§7、`docs/ui-references/notes.md` |
| 10 | Wave 8–9 视觉 | 首页背景用纯 CSS 几何场景还是参考图重建底图？ | ① 纯 CSS 冰山/水波；② 直接贴原图；③ 去 UI 重建底图 + 真实 DOM 组件叠加 | ③ 用 `scripts/make-scene-assets.py` 从参考图去除 UI 后重建 `bg-light.jpg` / `bg-dark.jpg`，界面组件仍为真实 DOM，不整图贴原图 | `scripts/make-scene-assets.py`、`src/static/bg-light.jpg`、`src/static/bg-dark.jpg` |
| 11 | Wave 10–13 视觉验收 | 深色背景有哪些禁忌？浅色过曝算不算通过？ | ① 纯黑更「夜」；② 深灰蓝非纯黑；浅色保持高亮白 | ② 深色必须非纯黑、无重阴影、无多余插画；浅色调回淡蓝白天空 + 底部柔和但清楚的水波 + 漂浮冰山层次；无矩形补丁/竖框 | `state.md` Wave 10–13、`src/static/bg-dark.jpg`、`src/static/bg-light.jpg` |
| 12 | Wave 6 文案 | 首页示例词是否随待学队列变化？ | ① 每次随机取待学词；② 固定示例 `balance` | ② 固定 `balance / n. 平衡；余额 / You must keep a balance.` + 中文译文，取词库数据；环形进度显示真实已点亮百分比 | `src/pages/index/index.vue`、`ui-spec.md` §6、Wave 7 记录 |
| 13 | Wave 12 词库 | 例句是否需要中文翻译？ | ① 只保留英文例句；② 331 条全部补 `exampleZh` | ② 331 条逐条补例句中文翻译，校验脚本纳入必填且含汉字；卡片/翻卡背面以次要小字展示，不改 SRS/存储 | `src/data/vocab.json`、`spec.md` §4.1、`scripts/validate-vocab.mjs` |
| 14 | Wave 14–16 小程序兼容 | 微信开发者工具报 WXSS 通配符报错、静态资源 404、组件样式告警、主题按钮被胶囊遮挡怎么办？ | ① 用条件编译保留通配符重置；② 改为显式标签选择器；主题按钮留右上角 | ② 移除 `*` 重置，改用显式标签选择器；资源路径统一 `/static/...`；组件样式改纯类选择器；小程序端主题按钮停左上角并用 `getMenuButtonBoundingClientRect()` 对齐胶囊，H5 保持右上角 | `src/styles/base.css`、`src/components/ThemeToggle.vue`、`src/pages/index/index.vue`、`state.md` Wave 14–16 |
| 15 | Wave 17 发音 | 是否补单词发音？用什么接口、是否改词库（如加音频字段）？ | ① 不加发音；② 用云存储音频并扩字段；③ 公开有道接口 `dict.youdao.com` + InnerAudioContext | ③ 有道 `type=2`，`encodeURIComponent(word)`；单实例先 stop 再播，失败静默降级；不改词库/SRS/布局，只加喇叭按钮 | `src/utils/speech.js`、`src/components/PronounceButton.vue`、`state.md` Wave 17 |
| 16 | Wave 19 持久化缺陷 | 记录切出再进入会消失，是页面清空还是存储问题？ | ① 每次进入记录页重建空仓库；② 仅本地存储为空时才初始化，已有数据保留 | 排查确认为 H5 下 `window.uni` 为空壳导致存储落回内存 Map；改为驱动顺序「完整 uni → 小程序 wx → H5 localStorage → 测试内存」，Key 不变、页面不清空 | `src/storage/adapter.js`、`src/utils/theme.js`、`src/utils/sessionBus.js`、`state.md` Wave 19 |
| 17 | Wave 18/20 发布 | H5 公开链接怎么给组员？ | ① 只给主域名；② 给带 `?sharecode=...` 的完整链接 | ② 必须带 `?sharecode=ULIY2Q4HRU`（不带主域名返回 403）；链接写入 `README.md`，每次修复后重新构建并覆盖发布同一链接 | `README.md`「H5 公开网址」、`state.md` Wave 18 / 发布记录 |
| 18 | Wave 20 交付 | 文档需要补齐哪些？能否为截图改代码？ | ① 只需四文档；② 补索引/清单/问答/测试模板 + 10 张截图，不改界面与业务 | ② 只做文档与截图：新增 `docs/research.md`、`docs/ui-references/notes.md`、`docs/checklist.md`、`docs/grill-me.md`、`docs/test-notes.md` 与 `docs/screenshots/` 10 张；词库/SRS/布局/业务零改动 | `docs/`、`state.md` Wave 20 |

## 待确认 / 后续事项（截至 2026-12-26）

| 事项 | 现状 | 需要谁决定 |
|---|---|---|
| 小程序体验版上传与体验成员 | 产物 `dist/build/mp-weixin` 已就绪（约 706KB），需微信开发者工具人工上传 | 项目负责人（用户） |
| 小程序正式上架（类目、隐私指引、审核） | 上架预留说明见 `docs/checklist.md` §2，尚未提交审核 | 项目负责人（用户） |
| 云同步打通 | 仅预留开关与云函数占位，首版不打通 | 如后续需要跨端同步再确认 |
| 组员测试反馈回收 | 模板见 `docs/test-notes.md`，尚未回收首轮反馈 | 全体成员 |
