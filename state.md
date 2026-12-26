# state.md — 进度台账

> 每次行动前必读；每完成一步立即回写本文件并给出 commit 信息。总控 Agent 维护 `main`，模块分支在 `D:\english-vocab-wt\<branch>` 独立 worktree 并行开发。

更新时间：2026-12-26 19:11 (GMT+8)　当前分支：`main`

## 1. 基线

- 仓库：`https://github.com/tang-qx/English-vocab-miniapp.git`，初始提交 `b774c6c chore: init repo`。
- 起点：微信云开发 QuickStart 模板（`miniprogram/` 原生 + `cloudfunctions/`），`appid: wx4cbfcac5315dc680`（公开标识）。
- 已确认架构：uni-app(Vue3+Vite) 单仓；迁移完成后删除旧 `miniprogram/` 模板页面，保留精简 `cloudfunctions/` 作可选云同步。
- 已确认 4 项：H5 优先「发布为应用」+ `base: './'` 兼容静态托管；词库统一为 CET-4 331 条（Wave 7 起 level 全为 `cet4`）；云同步先做预留开关、首版不打通。
- 正式名称（2026-12-25 确认）：「词落屿」，英文小标 `Words on the Isle`，氛围句 `Words beneath the surface.` /「每一个单词，都藏着一座冰山」；双主题玻璃风（浅色「通透玻璃风」+ 深色「深夜冰湖」）。历次更名与换肤均只改视觉/文案/文档，核心业务逻辑/词库/SRS/存储/单测均未重写。

## 2. 冻结契约状态

| 契约 | 位置 | 状态 |
|---|---|---|
| 数据模型（Word/Progress/Record/Session/Summary） | `spec.md` §4.1-4.6 | 已冻结 v1.0.0 |
| SRS 1/2/4/7/15 + 答错次日重现 | `spec.md` §4.3 | 已冻结 |
| Storage / Engine 接口 | `spec.md` §4.7-4.8 | 已冻结 |
| 页面路由与 TabBar | `spec.md` §4.9 | 已冻结 |
| 编译输出与双入口 | `spec.md` §5 | 已冻结 |
| 设计令牌与组件规范 | `ui-spec.md` | 已冻结 v1.3（双主题玻璃风 · 图2/图3 精修） |

## 3. 模块与分支进度

| 模块 | 分支 | worktree | 状态 | 负责人 |
|---|---|---|---|---|
| M0 文档与契约 | `main` | 主仓 | ✅ 已完成 | 总控 |
| M1 脚手架与设计系统 | `feat/scaffold` | `D:\english-vocab-wt\scaffold` | ✅ 已合并 | scaffold-agent |
| M2 词库与算法引擎 | `feat/data-engine` | `D:\english-vocab-wt\data-engine` | ✅ 已合并 | data-engine-agent |
| M3 持久化层 | `feat/storage-sync` | `D:\english-vocab-wt\storage-sync` | ✅ 已合并 | storage-agent |
| M4 页面与闭环 UI | `feat/pages-ui` | `D:\english-vocab-wt\pages-ui` | ✅ 已合并 | pages-ui-agent |
| M5 双入口与发布 | `main` | 主仓 | ✅ H5 已发布 / 小程序待体验版上传 | 总控 |
| 加分：调研 + UI 参考 | `docs/research` | `D:\english-vocab-wt\docs-research` | ✅ 已合并 | research-agent |

## 4. 执行波次

- **Wave 0（已完成）**：`main` 上建立 `agent.md / spec.md / ui-spec.md / state.md`，冻结全部数据契约。
  - Commit：`5cc2cbc docs: establish agent/spec/ui-spec/state and freeze data contracts`
- **Wave 1（已完成，3 条并行 worktree 均 --no-ff 合并回 main）**：
  1. `docs/research` → `193c516`：3 种学习方法调研（`docs/research/learning-methods.md`）+ 3 个 UI 参考拆解与线框（`docs/ui-references/`）；主闭环取 SRS+语境例句、词根仅润释义。
  2. `feat/data-engine` → `358d967`：`src/data/vocab.json` 331 条 CET-4/通用高频词（cet4 207 / gaokao 50 / core 74）、`engine/srs.js`、`session.js`、`scripts/validate-vocab.mjs`、`scripts/test-engine.mjs`；词库校验通过、6 组单测全通过。
  3. `feat/scaffold` → `226b976`：uni-app(Vue3+Vite) 骨架、`vite.config.js`(`base:'./'`)、`manifest.json`(H5 hash)、6 路由+4 tabBar、`styles/tokens.css` 逐字落地、`.gitignore` 与 `project.config.json` 适配 `dist/dev/mp-weixin`。
  - 合并提交：`35aff87`（research）、`e0589ae`（data-engine）、`90862af`（scaffold）。
- **Wave 2（已完成，2 条并行 worktree 均 --no-ff 合并回 main）**：
  1. `feat/storage-sync` → `8b06516`：`src/storage/adapter.js`、`repository.js`、`cloudSync.js`（默认关、静默降级）+ `scripts/test-storage.mjs`（8/8 通过）。
  2. `feat/pages-ui` → `258de34`：6 页面 + 5 组件 + 2 工具，落地新词→复习→结算闭环、逐词计时、记录明细按天回看、近 7 天柱状图 + 近 28 天热力图、云同步开关。
  - 合并提交：`03d3a30`（storage-sync）、`e91d968`（pages-ui）。
  - 集成校验：词库 331 条通过、engine 6/6、storage 8/8、39 处相对 import 零缺失。
- **Wave 3（已完成）**：
  - 迁移收尾（`80c2168`）：删除旧 `miniprogram/` 原生模板与 `uploadCloudFunction.sh`，精简 `cloudfunctions/` 为 `syncData` 可选云同步占位。
  - 双端构建验证通过：`npm run build:h5` → `dist/build/h5`（引用 `./assets/` 相对路径）；`uni build -p mp-weixin` → `dist/build/mp-weixin`（6 页面 + 4 tabBar）。
  - 公开 H5 主入口已发布：「发布为应用」生成分享链接 `https://ciguang-vocab-44077.app.workbuddy.host/?sharecode=ULIY2Q4HRU`（`verified: true`）。
  - 小程序体验版：需用微信开发者工具导入 `dist/build/mp-weixin`（或 `dist/dev/mp-weixin`）上传并添加体验成员，由用户操作。
- **Wave 4（已完成，2026-12-25 更名 + 冰蓝换肤）**：
  - 全局统一为「词落屿」（manifest / pages / index.html / H5 title / 导航栏 / 文档 / 线框全同步，零残留）。
  - 主题换肤为冰蓝极简学习风：`tokens.css` / `base.css` / `uni.scss` 全面替换为淡蓝白/雾蓝/深海蓝灰系列令牌，圆角 18px、轻柔偏蓝阴影；清除全部旧暖白/墨绿色值。
  - 首页圆形冰蓝水面/星光封面（`coverImage` 预留可替换路径）+「词落屿」+ `Words on the Isle` / `Words beneath the surface.`+ 今日进度；单词卡翻面/卡片上浮/星光闪烁动效（0.25–0.28s）；页面底部浅水波装饰。
  - 补齐 4 项 × 2 态 tabBar 图标（`src/static/tabbar/`，`scripts/gen-tabbar-icons.mjs` 生成），`pages.json` 已配置。
  - 同步 `docs/ui-references`（3 md + 3 线框 + README）与 `ui-spec.md` / `spec.md` v1.1 / `agent.md` / `README.md`。
  - 保留单测全通过（词库 331、engine 6/6、storage 8/8）；双端构建通过；公开 H5 以「词落屿」重新发布。
- **Wave 5（已完成，2026-12-25 文案彻底统一 + 双主题玻璃风升级 + 封面素材落地）**：
  - 文案统一为「词落屿」/ `Words on the Isle` / `Words beneath the surface.` /「每一个单词，都藏着一座冰山」；统一全部标题与氛围句文案，消除旧版表述（index.html / manifest / H5 title / 首页 / 我的 / README / agent / spec / ui-spec / state / docs 全同步）。
  - 图1 圆形冰山 `WORDS` 封面保存为 `src/static/cover/words-isle.jpg`，首页圆形容器直接启用；图2/图3 仅作浅色玻璃与深夜冰湖风格参考，未整图贴背景。
  - 双主题令牌 `tokens.css` + `base.css` + `uni.scss`：`html[data-theme="light"|"dark"]` 与 `.theme-light/.theme-dark` 切换；浅色淡蓝白 + 半透明白卡 + 雾蓝，深色深灰蓝（非纯黑）+ 半透明深蓝卡 + 浅冰蓝柔光；两套文字对比度清晰。
  - 新增 `src/utils/theme.js` + `src/components/ThemeToggle.vue`：右上角圆形玻璃切换按钮，选择写入 localStorage/uni storage 刷新保持，默认浅色；同步导航栏颜色与 tabBar 样式/图标。
  - 单词卡升级为 CSS 3D 翻面（正面单词+音标，背面释义/例句/词根或等级兼容字段），不改动词库数据结构；首页「冰山进度」、玻璃卡片、淡圆形/水波/星光点缀、0.25–0.28s 动效。
  - tabBar 图标扩展为浅/深双主题各普通+选中共 16 个 PNG（`scripts/gen-tabbar-icons.mjs`），主题切换时由 `theme.js` 动态替换。
  - 更新 `ui-spec.md`（双主题规范）、`docs/ui-references`（README + 3 md + 3 线框 + 双主题参考表）、`spec.md` / `README.md` / `state.md`。
  - 保留单测全通过（词库 331、engine 6/6、storage 8/8）；`npm run build:h5` 与 `npm run build:mp-weixin` 均成功，产物含新封面/深色图标、无旧名旧色残留。
- **Wave 6（已完成，2026-12-25 按参考图重构首页 + 双主题玻璃质感精修 + 冰山文案统一）**：
  - 用本次图1 圆形冰山 `WORDS` 封面（1240×1244）覆盖 `src/static/cover/words-isle.jpg`，首页 104px 圆形容器直接引用。
  - 中文氛围句统一为「每一个单词，都藏着一座冰山」（首页 / 我的 / manifest / package.json / README / spec / ui-spec / state / docs 全同步）；全仓无「词光」「小岛」「词岛」等旧文案残留。
  - 首页按图2 构图重构：顶部右上角太阳/月亮切换 + 淡蓝白水面波纹/少量气泡星光背景（纯 CSS）+ 居中圆形封面 +「词落屿」/ `Words on the Isle` / `Words beneath the surface.` / 中文氛围句 + 连续天数胶囊 + 中间大玻璃单词卡（真实词库示例词 + 右侧 `conic-gradient` 环形进度显示已点亮百分比）+ 底部 220×52 胶囊「开始学习」按钮 + 今日进度摘要。
  - 双主题令牌精修：浅色 `--bg-card: rgba(255,255,255,0.80)` / `blur(12px)` / `shadow 0 8px 26px rgba(127,179,232,0.16)`，深色 `--bg-page: #142131` / `--bg-card: rgba(34,54,78,0.72)` / 冰蓝发光描边与微光；玻璃通透且文字清晰不发虚，阴影柔和偏蓝不重黑；动效 0.24–0.28s 克制。
  - `ui-spec.md` 升 v1.3，`docs/ui-references` 色值同步；`theme.js` 导航栏/tabBar 颜色同步新令牌。
  - 保留单测全通过（词库 331、engine 6/6、storage 8/8）；53 处 import 零缺失；`npm run build:h5` 与 `npm run build:mp-weixin` 均成功，产物无旧名旧色残留。
- **Wave 7（已完成，2026-12-25 按参考图严格还原 + 修复明显 Bug + 词库统一 CET-4）**：
  - 修复 tabBar 裂图根因：`theme.js` 中 `setTabBarItem` 由相对路径改为条件编译（H5 `/static/tabbar/`、小程序 `static/tabbar/`），并新增 `uni.setBackgroundColor` 同步原生页面背景；双端 4 图标完整清晰、深浅模式均可见。
  - 修复顶部重复「词落屿」：首页 `pages.json` 设 `navigationStyle: custom` 隐藏原生导航栏，移除页面内 `top-bar__brand`，仅保留 hero 一处主标题。
  - 修复首页示例词：固定为 `balance / n. 平衡；余额 / You must keep a balance.`（优先取词库数据），不再随待学队列变化；卡片约束宽度，环形进度完整显示不被裁切。
  - 底部「今日学习记录」由占位改为规整小玻璃卡：显示今日记录明细（时间/内容/结果）或干净空状态文案+轻图标，附今日新词/待复习/已掌握进度，无裂图。
  - 浅色严格对齐图2（淡蓝白水面+柔和波纹+少量气泡星光、`--btn-bg` 雾蓝渐变按钮、圆形冰山封面+四行文案），深色严格对齐图3（深灰蓝湖面非纯黑+发光玻璃卡+细亮边光+深色顶栏底栏）；`.page` 补 `background: var(--bg-page)` 杜绝深色模式文字落在浅底上。
  - 词库 `src/data/vocab.json` 331 条 level 全统一为 `cet4`（校验脚本通过，SRS/存储/单测未动）；「我的」页与 `WordCard` 等级标签只显示 CET-4，不再出现高考/核心高频混合分类。
  - 清理无用残留：`.gitignore` 补 `.preview/`；无旧 `miniprogram/`、quickstart 页面、旧名/密钥文件。
  - 保留单测全通过（词库 331、engine、storage）；53 处 import 零缺失；双端构建均成功；Edge 无头截图核验浅色/深色首页、我的页、今日学习记录均对齐参考图。
- **Wave 8（已完成，2026-12-25 严格以浅色/深色参考图为基准精修首页视觉，核心逻辑零改动）**：
  - 浅色首页严格对齐图2：淡蓝白天空→浅蓝水面波纹（细微水平反光、4 个透明气泡与 4 颗小星光，无雪花/多余插画）；顶部居中圆形图1 冰山封面（桌面 100px / 移动 84px）+ 干净两行「Words beneath the surface」/「每一个单词，都藏着一座冰山」，删除重复中文主标题、英文小标与多余空行；宽幅居中玻璃卡（桌面 480px 上限）左列固定 `balance` + 音标 `/ˈbæləns/` + `n. 平衡；余额` + `You must keep a balance.`，右侧柔和雾蓝环形进度（CSS mask 透明内孔、无数字遮挡）；底部雾蓝胶囊「开始学习」；「今日学习记录」缩为极淡一行入口「今日学习记录 · 去记录页」跳转记录页，首页一屏一个重点。
  - 深色首页严格对齐图3：深灰蓝湖面/夜空（非纯黑）、暗夜光晕、圆润冰山剪影与湖面波纹倒影、少量星光；冰蓝细亮边 + 内微光半透明玻璃卡（文字居中、清晰不发虚）、右侧竖向发光进度条、冰白蓝发光胶囊按钮；深色下隐藏圆形封面，由大冰山剪影承接顶部视觉。
  - 双主题继续由 `tokens.css` CSS 变量 + `html[data-theme="light"|"dark"]` / `.theme-light|.theme-dark` 驱动，新增 `--shadow-btn`；右上角太阳/月亮按钮、`localStorage` 持久化（首次默认浅色）；动效 200–300ms 克制；桌面端背景全幅铺开、内容最大宽居中，移动端单列居中。
  - 保留 331 条 CET-4 词库、SRS 1/2/4/7/15、本地存储、学习闭环、翻卡、记录统计、单测与双主题 tabBar 图标（无裂图）；`.gitignore` 去 UTF-8 BOM 并逐项核对敏感忽略规则。
  - 验证：`validate-vocab` 331 条全 `cet4`、`test-engine` 6/6、`test-storage` 8/8 全通过；`npm run build:h5` 与 `uni build -p mp-weixin` 均成功；CDP 精确视口（390×844 移动端 / 1080×680 桌面端）核验浅色首页、深色首页、我的页预览均严格对齐参考图；`git status` / `git ls-files` 及全历史检查确认无密钥、`.env*` 或 `project.private.config.json` 入库。
- **Wave 9（已完成，2026-12-25 改为「参考图底图/分层素材 + 真实 DOM 交互组件叠加」）**：
  - 彻底移除首页纯 CSS 几何冰山、三角、波纹、星光与气泡场景，改为参考原图修复底图 + `<image mode="aspectFill">` 铺底（双端兼容，小程序 WXSS 不支持本地路径 background-image）。
  - 新增可复现脚本 `scripts/make-scene-assets.py`（Pillow + OpenCV 分块定向插值 / 羽化 / 冰山光影柔化），由用户上传的 3 张参考原图生成 3 份高清分层素材：`src/static/bg-light.png`（2048×1088，擦除原图中央 UI，保留淡蓝白天空、真实水波反光、气泡星光）、`src/static/bg-dark.png`（2048×1088，擦除展示窗框/红绿灯/标题/卡片文字/按钮/竖向进度条，保留深灰蓝夜空、大暗圆、漂浮冰山、水波倒影、星光）、`src/static/isle-icon.png`（1240×1244，图1 圆形冰山封面原图）。
  - 首页严格 1:1 DOM 叠加：顶部圆形封面 +「词落屿」/ `Words on the Isle` / `Words beneath the surface.` /「每一个单词，都藏着一座冰山」四层干净居中；中间磨砂玻璃卡（多层柔和渐变、细白/冰蓝内发光边、柔和偏蓝阴影，左侧固定 `balance` + 音标 `/ˈbæləns/` + `n. 平衡；余额` + `You must keep a balance.`，右侧雾蓝环形/深色竖向发光进度）；底部雾蓝/冰蓝发光胶囊「开始学习」；今日学习记录缩为极淡一行入口。深色下隐藏圆形封面，由底图真实冰山承接图3顶部视觉。
  - 双主题 `tokens.css` CSS 变量 + `html[data-theme]` / `.theme-light|.theme-dark`，右上角太阳/月亮切换并 `localStorage` 持久化（首次默认浅色）；`App.vue` 补 `onShow` 同步主题及 H5 `.uni-tabbar` 深色样式覆盖，修复深色模式底栏透白；底部 tabBar 深浅双主题图标无裂图。
  - 核心逻辑零改动：331 条纯 CET-4 词库、SRS 1/2/4/7/15、本地存储、学习闭环、翻卡、记录统计与单测全部保留并通过；`npm run build:h5` 与 `uni build -p mp-weixin` 均成功；CDP 精确视口（390×844 / 1080×608）核验浅色桌面/移动、深色桌面/移动、我的页 5 张预览。
  - 备注：3 张高清 PNG 合计约 3.9MB；后续上传小程序体验版若受 2MB 主包限制，可改分包/托管或适度压缩，当前保留高清以对齐参考图质感。
- **Wave 10（已完成，2026-12-25 去掉背景方框与模糊补丁 + 全屏固定铺底 + JPG 压缩至 <2MB）**：
  - 背景层改为全屏固定铺满：`.scene` 使用 `position: fixed; inset: 0; z-index: -1; background-size: cover; background-position: center; width: 100vw; min-height: 100vh/100dvh`，`.page.index-page` 设 `isolation: isolate; background: transparent; max-width: none; padding: 0`，`html/page/body/#app` 的 margin/padding 清零并 `min-height: 100dvh`；移除固定裁剪容器、滤镜与外框阴影，桌面/移动均无中间竖条或上下灰白块。H5 通过 Vite 资源引用生成相对路径，小程序通过全屏固定 `<image mode="aspectFill">` 铺底（相对 `static/...` 路径）。
  - 重做 `scripts/make-scene-assets.py`：浅色按行邻域插值去 UI 与虚线残影；深色从参考图干净外带重建夜空/水面基底，再按亮度差提取真实冰山、星光、水波反光图层并排除 UI 笔画，补全磨砂玻璃后柔润冰山体量，彻底消除原展示窗方框与周围模糊补丁。旧 3 张 PNG 删除，输出 `bg-light.jpg`（148KB）、`bg-dark.jpg`（73KB）、`isle-icon.jpg`（35KB）。
  - 玻璃卡精修：浅色半透明白玻璃、26px 圆角、16px 模糊、1px 白/冰蓝高光边、多层柔和偏蓝阴影，深蓝加粗 `balance` + 音标/释义/例句，右侧柔和雾蓝环形进度；深色冰蓝细亮边 + 内微光玻璃卡与竖向发光进度；移动端卡片宽 `calc(100% - 48px)`、桌面内容上限 500px 居中。
  - `ThemeToggle.vue` 改为清晰太阳（带 8 道光芒）/ 弯月 SVG（H5），小程序配同造型 PNG，42px 半透明玻璃底，localStorage 保持、首次默认浅色。
  - 验证：`validate-vocab` 331 全 `cet4`、`test-engine` 6/6、`test-storage` 8/8 全通过；`npm run build:h5` 与 `uni build -p mp-weixin` 均成功；`dist/build/mp-weixin` 总大小 658KB（<2MB）；CDP 精确视口（390×844 / 1080×608）核验浅色移动/桌面、深色移动/桌面、我的页 5 张预览；`git status` / `git ls-files` 及全历史检查确认已检查无密钥/私有配置入库，无「词光/高考词汇」UI 残留。
- **Wave 11（已完成，2026-12-25 按新深色参考图彻底去竖框/模糊、亮化玻璃卡与雾蓝按钮、高对比太阳月亮）**：
  - 底图重做 `scripts/make-scene-assets.py`：浅色以 `IMG_20261225_003009.png` 为基底，「核心区 alpha=1 + 羽化过渡」精确擦除圆形封面/标题/玻璃卡/按钮（含阴影高光），水面段用同排真实波纹镜像平铺并逐行亮度对齐，输出 `bg-light.jpg`（117KB）；深色改用用户最新参考图 `IMG_20261225_182740.png`，擦除展示窗细框/顶栏/三色点/标题/按钮/竖向进度条，整块参考玻璃卡（含亮边、文字、磨砂白光及底部辉光）用两侧真实冰山翼低频色阶按行续接，避免与 DOM 卡形成双框，保留上方真实冰山尖、两侧冰山翼、星光与水面倒影，输出 `bg-dark.jpg`（173KB）；`isle-icon.jpg`（35KB）不变。
  - 视觉精修：`.scene` 固定全屏 `height: 100dvh; background-size: cover; background-position: center`，`html/body/page` 背景同色系（浅 `#E6F0FA` / 深 `#0B1624`）、边距清零；浅色玻璃卡 `linear-gradient(135deg, rgba(255,255,255,0.72), rgba(238,247,255,0.46))` + `blur(18px) saturate(140%)` + 白/冰蓝高光边 + 多层偏蓝柔阴影，`#14243B` 深蓝加粗 `balance` + 细柔浅蓝环形进度；雾蓝半透明胶囊按钮（50/52px）；深色冰蓝发光玻璃卡与竖向柔光进度、冰白蓝胶囊按钮；移动端内容 `calc(100vw - 40px)`、桌面端上限 540px 居中。
  - `ThemeToggle.vue` 与小程序 PNG 同步换为实心太阳（8 道粗光芒，深蓝 `#183C63`）/ 实心冰白弯月，44px 圆形玻璃底、高对比一眼可辨，localStorage 保持、首次默认浅色。
  - 验证：331 条纯 CET-4 词库、SRS、本地存储、记录统计与单测零改动且全通过（331 全 `cet4`、`test-engine` 6/6、`test-storage` 8/8）；`npm run build:h5` 与 `uni build -p mp-weixin` 均成功；`dist/build/mp-weixin` 733KB（<2MB）；CDP 精确视口（390×844 / 1080×608）核验浅色移动/桌面、深色移动/桌面、我的页 5 张预览，手机端无竖方框与周围模糊；`git status` / `git ls-files` 及全历史检查确认已检查无密钥/私有配置入库、无「词光/高考词汇」UI 残留。
- **Wave 12（已完成，2026-12-25 补齐 331 条例句中文翻译，视觉布局不变）**：
  - `src/data/vocab.json` 331 条 CET-4 词条逐条新增 `exampleZh`（例句准确中文翻译），原 `id/word/phonetic/meaning/example/level` 字段逐条比对零改动；`scripts/validate-vocab.mjs` 将 `exampleZh` 纳入必填并校验含汉字（7 字段齐全、331 全通过）。
  - `src/pages/index/index.vue`：首页示例卡英文例句下方新增 11px 更浅次要文字「你必须保持平衡。」（与固定示例 `You must keep a balance.` 对应）；`src/components/WordCard.vue`：学习页 3D 翻卡背面英文例句下方以 11px `--text-hint` 显示 `word.exampleZh`，同时微调背面间距避免拥挤，布局与参考图一致。
  - 同步更新 `agent.md`、`spec.md`（Word 契约 7 字段与校验规则）、`ui-spec.md`（翻卡例句译文说明）。
  - 验证：`validate-vocab` 331 全 `cet4` 且 `exampleZh` 331/331 有效、`test-engine` 6/6、`test-storage` 8/8 全通过；`npm run build:h5` 与 `uni build -p mp-weixin` 均成功；`dist/build/mp-weixin` 745KB（<2MB）；CDP 核验浅色/深色首页与浅色/深色翻卡预览，中文译文清晰不挤；已检查无密钥/私有配置入库。
- **Wave 13（已完成，2026-12-25 背景整屏重建：深色彻底去暗色圆顶/竖条、浅色去曝气并恢复水波冰山层次）**：
  - 深色 `scripts/make-scene-assets.py::make_dark()`：在原有轮廓续接/冰体色带/水纹镜像/低频调和/交叉淡化基础上，最后一步整片重建连续夜空——按原图两侧干净天空列实测纵向色阶（夜空 `rgb(46,62,87)` → 地平线雾光 `rgb(70,110,146)` → 入水暗带 `rgb(32,54,86)`）整屏铺设，仅在水平/垂直边缘做羽化衔接；下边界沿冰山脊线（主冰体 x 560..1420）收口、其余沿远湖地平线收口，并叠加极低幅湖心柔光、低频起伏、细颗粒与 130 颗稀疏星点；同步修正进度条带（改用旧窗外右侧干净天空带平铺）、形态学压平山脊 V 形缺口、局部 inpaint 修中央暗缺口。结果：暗色圆顶/竖框投影/旧窗晕圈/浮空旧冰峰全部消失，整屏为连续深灰蓝夜湖 + 单座冰山 + 水波倒影，`bg-dark.jpg` 1920×964 / 156KB（150~350KB 区间）。
  - 浅色 `make_light()`：修正通道顺序（BGR）压回偏暖，改回淡蓝白 `rgb(204..236,222..245,238..253)`；水面段改为整条统一镜像重建（行基色 + 真实水波残差，取消硬截断与局部块），消除按钮/卡片矩形补丁；远山冰山改为更柔的淡蓝白层叠（顶部抗锯齿 + 山脚融雾 + 淡倒影），`bg-light.jpg` 1920×1020 / 158KB。
  - 首页未新增/保留任何半透明矩形容器或伪元素盖在背景上：`.scene` 仅全屏铺底，背景上只有圆形封面、玻璃卡本体与胶囊按钮等真实组件，`.index-page::after{display:none}` 保持。业务逻辑、331 条 CET-4 词库、SRS、存储、页面结构与单测零改动。
  - 安全与入库检查：`.gitignore` 已覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`（另含 `.preview/`、`cloudfunctions/*/node_modules/`）；`git ls-files` 无敏感文件/无 `project.private.config.json`；全仓 grep 无 AppSecret/API Key/token/云函数密钥/个人隐私配置（仅 `agent.md` 有禁止入库的规则文字）；3 张参考原图仅在 `docs/ui-references/ref1~3.png`，`src/static` 与 `dist/build/mp-weixin/static` 只有 `bg-dark.jpg / bg-light.jpg / isle-icon.jpg`，无 `ref*.png`；无「词光/高考词汇」残留；核心文件（`.git`、`src/`、`src/data/vocab.json`、`docs/`、`agent.md`、`spec.md`、`ui-spec.md`、`state.md`、`scripts/validate-vocab.mjs`、`cloudfunctions/syncData`）均在。
  - 验证：`node scripts/validate-vocab.mjs` 331 全 `cet4` 无错、`node --test scripts/test-engine.mjs scripts/test-storage.mjs` 14/14 通过；`npm run build:h5` 与 `npm run build:mp-weixin` 均成功，`dist/build/mp-weixin` 总大小 689KB（<2MB）；CDP 精确视口（390×844 / 1080×608）重截浅色/深色桌面与手机、我的页、翻卡共 7 张预览确认。已检查无密钥/私有配置入库。
- **Wave 14（已完成，2026-12-25 修复微信开发者工具 WXSS 编译报错：移除通配符选择器）**：
  - 根因：`src/styles/base.css` 的全局盒模型重置使用 `*, *::before, *::after { box-sizing: border-box }`，被原样编入 `app.wxss`，而微信小程序 WXSS 不支持通配符选择器，导致 `./app.wxss(1:3138): unexpected token '*'`。
  - 修复：仅改样式选择器——替换为显式标签选择器 `html, page, body, #app, view, text, image, button, input, textarea, scroll-view, navigator, label, form, swiper, swiper-item { box-sizing: border-box }`（H5 与小程序均支持）；同步排查 `src` 下 `.vue/.css/.scss` 全部样式，确认无其他以 `*` 开头或 `> *` 形式的组合选择器，`uni.scss`、`tokens.css` 无通配符写法。未改动任何业务逻辑、词库、SRS、存储与页面结构。
  - 验证：`npm.cmd run build:mp-weixin` 成功；脚本扫描 `dist/build/mp-weixin/**/*.wxss` 全部选择器（去注释后）通配符数量为 0，`app.wxss` 内已为显式选择器列表；`npm run build:h5` 同样成功（H5 与小程序样式一致）。需在微信开发者工具重新导入 `dist/build/mp-weixin` 验证。
- **Wave 15（已完成，2026-12-25 修复小程序静态资源路径与组件 wxss 选择器告警）**：
  - 静态资源路径：首页 `src/pages/index/index.vue` 小程序端 `bgImage`/`coverImage` 由 `static/...` 改为根目录绝对路径 `/static/bg-dark.jpg`、`/static/bg-light.jpg`、`/static/isle-icon.jpg`；`src/components/ThemeToggle.vue` 统一 `iconPrefix = '/static/theme/'`（去掉条件编译的相对前缀），修复编译后模板把相对路径拼成 `pages/index/static/...`、`components/static/theme/...` 导致的裂图。
  - 组件样式告警：`ThemeToggle.vue` 的 `html[data-theme="dark"] .theme-toggle`（标签 + 属性选择器，组件 wxss 不允许）改为模板绑定 `.theme-toggle--dark` 类（`:class="{ 'theme-toggle--active': active, 'theme-toggle--dark': isDark }"`），样式改写为纯类选择器；扫描其余组件编译后 wxss 均无标签/ID/属性选择器。
  - 验证：`npm.cmd run build:mp-weixin` 与 `npm run build:h5` 构建成功；产物 `pages/index/index.js`、`components/ThemeToggle.js` 资源路径均为 `/static/...`，`ThemeToggle.wxss` 仅含 `.theme-toggle*` 类选择器。未改动业务逻辑、词库、SRS、存储与页面结构。
- **Wave 16（已完成，2026-12-25 微信小程序主题按钮避让系统胶囊）**：
  - `src/pages/index/index.vue`：`.top-bar` 增加 `/* #ifdef MP-WEIXIN */` 条件编译，小程序端改停左上角（`left:16px; right:auto`），H5 保持右上角（桌面端居中偏移也加 `#ifdef H5` 保护）；页面 `onShow` 时调用 `uni.getMenuButtonBoundingClientRect()` 动态把按钮纵向中心对齐右上角胶囊（`top = rect.top + (rect.height - 44)/2`，失败时回退 CSS `status-bar + 14px`），44px 点击热区、不遮挡「词落屿」标题；仅改布局，未改配色与业务逻辑，切换/记忆/首次浅色逻辑不变。
  - 构建验证：`npm.cmd run build:mp-weixin`（693KB < 2MB）与 `npm.cmd run build:h5` 均成功，产物 `index.wxss` 含左上角 `.top-bar{left:16px;right:auto}` 且无 H5 桌面偏移规则。
  - 校验与检查：词库 331 全 `cet4` 通过；`node --test scripts/test-engine.mjs scripts/test-storage.mjs` 14/14 通过；`.gitignore` 覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`、`.preview/`；`git ls-files` 无敏感文件；3 张参考原图仅在 `docs/ui-references/ref1~3.png`；无「词光/高考词汇」残留（仅 state.md 历史记录）；核心文件齐全。已检查无密钥/私有配置入库。
- **Wave 17（已完成，2026-12-25 补齐单词发音入口与播放逻辑）**：
  - 新增 `src/utils/speech.js`：有道发音 `https://dict.youdao.com/dictvoice?audio=<encodeURIComponent(word)>&type=2`，`uni.createInnerAudioContext()` 单实例复用；连续点击先 `stop` 再改 `src` 播放避免叠音；`onError` 静默降级不影响答题；提供 `stopSpeak()` / `destroySpeak()`。
  - 新增 `src/components/PronounceButton.vue`：44px（小号 40px）点击热区、`catchtap` 阻止冒泡不触发翻卡；H5 用内联 SVG 跟随主题色，小程序用 `src/static/theme/speaker-dark.png` / `speaker-light.png`（暗色主题用冰白、浅色用深蓝，根路径 `/static/...`）。
  - 接入位置：首页玻璃卡 `balance` 旁（`index.vue`，负外边距收紧视觉占位不改原布局，`onHide` 停止、`onUnload` 销毁）；学习/复习翻卡正面单词旁与背面单词旁（`WordCard.vue`）；`study.vue` 切题时 `stopSpeak()`、`onHide` 停止、`onUnload` 销毁。
  - 校验：331 条全 CET-4 无错；`node --test scripts/test-engine.mjs scripts/test-storage.mjs` 14/14 通过；`npm.cmd run build:mp-weixin` 与 `npm.cmd run build:h5` 成功，主包 706KB（<2MB），产物主题目录含 speaker 双色图标。未改词库/SRS/存储/记录统计/现有布局与配色。
  - 安全与入库检查：`.gitignore` 覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`、`.preview/`；`git ls-files` 无敏感文件；全仓无 AppSecret/API Key/token/私钥；参考原图仅在 `docs/ui-references/ref1~3.png`；无「词光/高考词汇」残留；核心文件齐全。已检查无密钥/私有配置入库。
- **Wave 18（已完成，2026-12-25 README 记录 H5 公开网址）**：在 `README.md` 新增「H5 公开网址」小节，写入已发布验证可访问的链接 `https://ciguang-vocab-44077.app.workbuddy.host/?sharecode=ULIY2Q4HRU`（不带 sharecode 的主机名返回 403，已在文档中说明）；仅改文档，未改代码；已复核 `.gitignore`、`git ls-files` 与全仓内容，无密钥/私有配置入库。
- **Wave 19（已完成，2026-12-25 修复学习记录切页/刷新后丢失：存储驱动未真正落盘）**：
  - 根因：`src/storage/adapter.js::defaultDriver()` 只认 `globalThis.uni.getStorageSync`，而 H5 构建下 `window.uni` 为空壳（无存储方法），于是每次落回内存 Map；切出页面/刷新后记录、进度、统计与主题全部丢失。`theme.js`、`sessionBus.js` 直接调用 `uni.getStorageSync/setStorageSync` 在 H5 同样失效（主题与待学会话仅内存）。
  - 修复：存储驱动按「完整 uni → 小程序 wx（`#ifndef H5` 分支，编译映射到 vendor wx 代理）→ H5 `localStorage` → Node 内存回退」选择，H5 数据真正落 localStorage、小程序落 `wx.setStorageSync`；`theme.js` 与 `sessionBus.js` 统一改走 adapter 的 `getItem/setItem/removeItem`，Key 不变（`ev_records`/`ev_progress`/`ev_summaries`/`ev_meta`/`ev_settings`/`ev_session_bus`/`ciluoyu_theme`）。记录页/统计页 `onShow` 仅实时读取，不清空、不重建空仓库。词库 331、SRS、布局配色未改。
  - 新增单测（`scripts/test-storage.mjs`）：重新创建仓储实例仍读到既有记录、H5 空壳 uni 时回退 localStorage 读写删同键；`node --test` 16/16 通过；词库校验 331 全 CET-4。
  - 实测（重建 H5 + 无头 Edge 走完整闭环）：首页开始学习 → 10 词认识 → 结算 → 记录页 10 条 → 统计柱状 10/热力图/累计 10 → 切回首页再进记录/统计仍在 → 整页刷新后记录 10 条与统计仍在 → 切深色刷新仍为深色；`ev_meta/ev_progress/ev_session_bus/ev_records/ev_summaries` 均在 localStorage。
  - 构建：`npm.cmd run build:mp-weixin` 706KB（<2MB）、`npm.cmd run build:h5` 成功。安全：`.gitignore` 覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`、`.preview/`；`git ls-files` 无敏感文件；无 AppSecret/密钥/私有配置；参考原图仅 `docs/ui-references/ref1~3.png`；无「词光/高考词汇」残留；核心文件齐全。已检查无密钥/私有配置入库。
- **Wave 20（已完成，2026-12-26 文档补齐：调研索引 / 图1-3 借鉴点 / 交付核对清单 / 需求澄清问答 / 成员测试模板 + 10 张实测截图）**：
  - 保留原有 `docs/research/learning-methods.md` 与 `docs/ui-references/` 下 `ref1~3.png`、三份拆解 md、三份线框 svg、`README.md` 不动；在 `docs/` 根目录新增 5 份文档：
    - `docs/research.md`：调研索引入口，汇总三种学习方法（SRS / 词根词缀语义场 / 语境例句+主动回忆）对比表与「用 SRS 定节奏，用语境例句+主动回忆定质量，用词根词缀润释义」结论，附结论到实现映射与单测说明，链接回原文。
    - `docs/ui-references/notes.md`：基于现有 README 写图1（圆形冰山封面）、图2（浅色通透玻璃风）、图3（深色深夜冰湖）的借鉴点 / 项目落地 / 不照搬点，另含三产品参考索引、共同结论、文件清单与声明（原图仅归档 docs、不进小程序包）。
    - `docs/checklist.md`：16 项加分项逐项打勾 + 证据路径（双入口、10 张截图、331 词 JSON、闭环、SRS、持久化、记录字段、使用痕迹、7 天柱状图/热力图、调研、3 UI 参考、四文档、GitHub 提交、worktree 多 agent、云同步降级、上架预留说明），并附上架预留说明 8 条与安全入库自查。
    - `docs/grill-me.md`：18 条需求澄清问答记录（问题 / 候选权衡 / 确认结论 / 落地证据）+ 待确认事项。
    - `docs/test-notes.md`：成员测试反馈模板（轮次信息、5 分钟冒烟路径、22 项功能检查清单、缺陷记录表、体验反馈、边界场景、结论签名、已知说明）。
  - 新增 `docs/screenshots/` 10 张实测截图（`01-home-light-mobile` ~ `10-home-dark-desktop`），由 `dist/build/h5` 无头浏览器按 390×844 / 1080×608 视口走真实闭环（开始学习→翻卡→答完 10 词→结算→记录→统计→我的→桌面浅/深色）截取，作为清单第 2 项证据。
  - 复核根目录 `agent.md / spec.md / ui-spec.md / state.md / README.md` 内容完整；未改动界面、业务逻辑、331 CET-4 词库、SRS、存储与真机布局。
  - 安全与入库检查：`.gitignore` 覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`、`.preview/`；`git ls-files` 无敏感文件；全仓无 AppSecret/API Key/token/私钥/私有配置；3 张参考原图仅 `docs/ui-references/ref1~3.png`，`src/static` 与 `dist/build/mp-weixin/static` 仅含 `bg-dark.jpg / bg-light.jpg / isle-icon.jpg / tabbar / theme`，无 `ref*.png`；核心文件（`.git`、`src/`、`src/data/vocab.json`、`docs/`、`agent.md`、`spec.md`、`ui-spec.md`、`state.md`、`scripts/validate-vocab.mjs`、`cloudfunctions/syncData`）齐全。已检查无密钥/私有配置入库。
- **Wave 21（已完成，2026-12-26 云同步可选配置与文档补齐，界面/331 CET-4 词库/SRS/本地存储零改动）**：
  - 新增 `src/config/cloud.js`：`CLOUD_ENV_ID = ''`（保持为空，未填真实云环境 ID），提供 `normalizeCloudEnvId` / `isPlaceholderCloudEnvId` / `isCloudConfigured` / `isH5Runtime` / `isCloudSyncAvailable` / `getCloudConfig`；空 ID 或占位值（`your-env-id`、`TODO`、`placeholder`、`change-me`、`xxx` 等）一律判定未配置；H5 运行时固定关闭云同步；不含 AppSecret、API Key 或任何私有配置。
  - `src/storage/cloudSync.js` 仅在开关判定 `isEnabled()` / `setEnabled()` 入口读取 `isCloudSyncAvailable()`（本地存储 adapter/repository、键名与读写逻辑完全未动）；空/占位 ID 下 `isEnabled()` 恒 `false`、`setEnabled(true)` 返回 `false`、`push/pull` 返回 `{ ok:true, skipped:'disabled' }`，不报错、不发起云请求，失败静默降级本地；H5 端固定关闭，继续走 `localStorage`，不受影响。
  - `README.md` 新增「云同步（可选）」小节与目录说明：写清环境 ID 配置步骤、云函数占位 `cloudfunctions/syncData` 接入方式、空/占位 ID 自动降级与 H5 不受影响的说明，以及只填公开环境 ID、禁止提交 AppSecret 的安全约定。
  - `scripts/test-storage.mjs` 更新并新增 H5 用例：覆盖空/占位 ID 自动关闭、真实 ID 才可开启、云调用异常静默返回且本地记录完好、H5 固定关闭；`node --test scripts/test-engine.mjs scripts/test-storage.mjs` 17/17 通过；`node scripts/validate-vocab.mjs` 331 全 `cet4` 通过；`npm.cmd run build:mp-weixin`（707KB < 2MB）与 `npm.cmd run build:h5` 均成功。
  - 安全与入库检查：`.gitignore` 覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`、`.preview/`、`cloudfunctions/*/node_modules/`；`git ls-files` 与全仓扫描无密钥/私有配置/AppSecret/token（命中项仅为禁止入库说明文字与 `tokens.css`）；3 张参考原图仅 `docs/ui-references/ref1~3.png`，`src/static` 与小程序产物无 `ref*.png`；核心文件齐全。已检查无密钥/私有配置入库。
- **Wave 22（已完成，2026-12-26 修复深色中央冰山入水水平切线与浅色水面水平接缝，仅改背景底图与生成脚本）**：
  - `scripts/make-scene-assets.py::make_dark()`：天空下边界羽化改为随区域变化（冰峰脊线 14px、远湖地平线 30px），消除横贯全幅的硬水线；新增「冰山入水融合」阶段——入水线 ±2.5px 轻微起伏、冰脚 ±7px 波纹形变、±50px 竖向柔化、外侧同高度薄雾轻覆、压缩镜像冰体 + 横向水波位移 + 深度衰减的柔和倒影，以及水面横向窄带/宽带平滑消除旧窗拼接竖缝。中央区域最大相邻行梯度由 17.45 降至 9.59（现为自然水波），冰山不再像被水平切开贴在湖面。
  - `make_light()`：水面基色与双相位镜像水波按 110px 平滑过渡（替代 `Y_HORIZON` 处硬切），叠加纵向轻柔化打散规则菱形条纹；中央最大相邻行梯度由 2.79 降至 1.19，未见明显水平接缝。
  - `src/static/bg-dark.jpg` 1920×964 / 170KB，`src/static/bg-light.jpg` 1920×1020 / 169KB；未动 `src/static/isle-icon.jpg`、`tabbar/`、`theme/` 图标、UI 布局、331 CET-4 词库、SRS、存储与业务逻辑；深灰蓝夜湖、星光、非纯黑与原构图比例保持，参考原图 UI 未贴回。
  - 验证：无头浏览器按 390×844 实测深色/浅色首页预览，冰山入水与倒影自然；`node scripts/validate-vocab.mjs` 331 全 `cet4`、`node --test scripts/test-engine.mjs scripts/test-storage.mjs` 17/17 通过；`npm.cmd run build:mp-weixin`（735KB < 2MB）与 `npm.cmd run build:h5` 均成功。
  - 安全与入库检查：`.gitignore` 覆盖 `node_modules/`、`dist/`、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`.env.*`、`*.key`、`.DS_Store`、`.preview/`、`cloudfunctions/*/node_modules/`；`git ls-files` 与全仓扫描无 AppSecret/密钥/私有配置；3 张参考原图仅 `docs/ui-references/ref1~3.png`，`src/static` 与 `dist/build/mp-weixin/static` 只有 `bg-dark.jpg / bg-light.jpg / isle-icon.jpg / tabbar / theme`，无 `ref*.png`；核心文件齐全。已检查无密钥/私有配置入库。

## 9. 全量验收核对

| 要求 | 状态 |
|---|---|
| 双入口（小程序体验版 + 公开 H5） | ✅ H5 已上线；小程序产物已构建，待上传体验版 |
| 真实学习记录（时间/内容/结果/耗时 + 按天回看） | ✅ `records` 页 + `repository` + 明细字段 |
| 独立 JSON 词库 300+（音标/释义/例句/例句中文翻译） | ✅ 331 条 CET-4，7 字段校验通过 |
| 学习闭环（新词→复习→结算） | ✅ index/study/result 三页串联 |
| 间隔重复 1/2/4/7/15 + 答错次日重现 | ✅ `srs.js` + 6 组单测 |
| 本地持久化独立可靠 + 云同步可选降级 | ✅ `adapter/repository/cloudSync` + 8 组单测 |
| 加分项（3 方法调研/使用痕迹/柱状+热力图/3 UI 参考/4 文档/清晰提交/worktree） | ✅ 全部落地 |

## 5. Commit 索引

| 分支 | Commit | 内容 |
|---|---|---|
| `main` | `b774c6c` | chore: init repo（基线） |
| `main` | `5cc2cbc` | docs: establish agent/spec/ui-spec/state and freeze data contracts（Wave 0） |
| `docs/research` | `193c516` | docs: add 3 learning-method researches and 3 UI references |
| `main` | `35aff87` | merge: integrate docs/research into main (Wave 1) |
| `feat/data-engine` | `358d967` | feat: add 300+ CET-4 vocab dataset and spaced-repetition engine |
| `main` | `e0589ae` | merge: integrate feat/data-engine into main (Wave 1) |
| `feat/scaffold` | `226b976` | build: scaffold uni-app Vue3+Vite with dual-end config and design tokens |
| `main` | `90862af` | merge: integrate feat/scaffold into main (Wave 1) |
| `main` | `caaaa8d` | docs: update state.md after Wave 1 merge |
| `feat/storage-sync` | `8b06516` | feat: add reliable local storage repository and optional cloud sync stub |
| `main` | `03d3a30` | merge: integrate feat/storage-sync into main (Wave 2) |
| `feat/pages-ui` | `258de34` | feat: implement study loop, records and stats pages |
| `main` | `e91d968` | merge: integrate feat/pages-ui into main (Wave 2) |
| `main` | `1ee8305` | docs: update state.md after Wave 2 merge |
| `main` | `80c2168` | chore: migrate to uni-app single repo, remove legacy template and simplify cloudfunctions |
| `main` | `05f744e` | docs: update state.md with Wave 3 completion and H5 publish |
| `main` | `8e29e01` | feat: rename to 词落屿, apply ice-blue theme, tabbar icons and motion（Wave 4） |
| `main` | `614d5b4` | docs: update state.md with Wave 4 rename/theme records |
| `main` | `c62e3fb` | feat: unify copy to 词落屿, dual-theme glass UI, cover asset and flip card（Wave 5） |
| `main` | `3bf1438` | docs: update state.md with Wave 5 dual-theme records |
| `main` | `51315ac` | feat: refactor home to reference layout, polish dual-theme glass, unify iceberg copy（Wave 6） |
| `main` | `a2a290c` | docs: update state.md with Wave 6 records |
| `main` | `59e9f7e` | fix: restore tabbar icons, remove duplicate title, align reference layout and unify CET-4 vocab（Wave 7） |
| `main` | `be482ca` | docs: update state.md with Wave 7 fix records |
| `main` | `f2d8f9a` | feat: align home visuals strictly to reference images（Wave 8） |
| `main` | `c703acd` | feat: use reference-derived scene assets with DOM overlay（Wave 9） |
| `main` | `f7c0ef7` | docs: update state.md with Wave 8 commit index |
| `main` | `52b2e00` | chore: normalize .gitignore encoding |
| `main` | `c099669` | docs: update state.md with Wave 9 commit index |
| `main` | `0452284` | fix: fullscreen fixed scene, remove frame blur, refine glass card and compress assets（Wave 10） |
| `main` | `67dab3a` | fix: remove vertical frame and blur, brighten glass card/button and clarify theme icons（Wave 11） |
| `main` | `c6baba1` | feat: add exampleZh translations for 331 CET-4 words and show under examples（Wave 12） |
| `main` | `21fcf8b` | fix: rebuild seamless dark night sky and balanced light water scene without exposure（Wave 13） |
| `main` | `6852fd0` | fix: replace wildcard selectors with explicit tag selectors for WXSS compatibility（Wave 14） |
| `main` | `fe04e8e` | fix: use root-relative static paths and class-only component selectors for mini program（Wave 15） |
| `main` | `b676aa4` | fix: move theme toggle to top-left on mp-weixin to avoid menu capsule（Wave 16） |
| `main` | `55b2856` | feat: add word pronunciation button and InnerAudio playback（Wave 17） |
| `main` | `5ea0016` | docs: add H5 public URL to README（Wave 18） |
| `main` | `cc8beaf` | fix: persist records via real storage driver on H5 and mp-weixin（Wave 19） |
| `main` | `edfd8ce` | docs: add research index, UI notes, checklist, Q&A and test notes with 10 screenshots（Wave 20） |
| `main` | `10bfd98` | feat: add optional cloud sync config with empty env auto-disable and document setup（Wave 21） |
| `main` | `c112a1f` | fix: blend iceberg waterline and reflections in dark/light scene assets（Wave 22） |
| `main` | `a157d34` | chore: ignore all .env.* variants in .gitignore |

## 6. Worktree 记录

| 分支 | worktree 目录 | 创建 | 合并回 main |
|---|---|---|---|
| `docs/research` | `D:\english-vocab-wt\docs-research` | Wave 1 | `35aff87` |
| `feat/data-engine` | `D:\english-vocab-wt\data-engine` | Wave 1 | `e0589ae` |
| `feat/scaffold` | `D:\english-vocab-wt\scaffold` | Wave 1 | `90862af` |
| `feat/storage-sync` | `D:\english-vocab-wt\storage-sync` | Wave 2 | `03d3a30` |
| `feat/pages-ui` | `D:\english-vocab-wt\pages-ui` | Wave 2 | `e91d968` |

## 7. 下一步

- 小程序体验版：用微信开发者工具导入 `dist/build/mp-weixin`（appid `wx4cbfcac5315dc680`）上传体验版并添加体验成员；如需 H5 内容更新，改完代码后 `npm run build:h5` 再重新「发布为应用」（会覆盖同一链接）。
- 云同步可选配置位于 `src/config/cloud.js`（环境 ID 默认空，空/占位自动关闭），云函数 `cloudfunctions/syncData` 已占位，后续填入真实环境 ID 后可按需打通。

## 8. 风险与备注

- 本地存储按设备隔离：小程序与 H5 数据首版各自独立，云同步预留但默认关闭，不作为验收阻塞项。
- 微信体验版需开发者工具上传并添加体验成员；公开 H5 通过「发布为应用」生成链接，解决非体验成员扫码打不开的问题。
