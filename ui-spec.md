# ui-spec.md — 视觉与交互规范

> 风格基调：**词落屿 · 双主题玻璃风**。名称「词落屿」，英文小标 `Words on the Isle`，氛围句 `Words beneath the surface.`，中文氛围句「每一个单词，都藏着一座冰山」。浅色为「通透玻璃风」（淡蓝白水面 + 半透明白卡 + 轻雾蓝阴影，参考图2构图），深色为「深夜冰湖」（深灰蓝非纯黑 + 半透明发光冰蓝玻璃卡 + 少量柔光，参考图3质感）。所有页面与组件遵循本文件，与 `spec.md` 配套。

## 1. 双主题设计令牌（`src/styles/tokens.css`）

通过 `html[data-theme="light" | "dark"]`（H5）与 `.theme-light` / `.theme-dark`（小程序页面根）切换，同一套变量名在两套主题下取值不同，业务组件无需关心主题。首次访问默认浅色，用户选择写入 `localStorage`（`ciluoyu_theme`），刷新后保持。

### 浅色 · 通透玻璃风（默认，参考图2）

| 变量 | 值 | 用途 |
|---|---|---|
| `--bg-page` / `--bg-sky` | `#EEF5FC` / `#F5F9FE` | 淡蓝白水面底色 / 上方雾光 |
| `--bg-card` | `rgba(255,255,255,0.80)` | 半透明白玻璃卡片（通透但不发虚） |
| `--bg-card-strong` | `rgba(255,255,255,0.94)` | 强白底（环形内圈、遮罩等） |
| `--bg-tint` / `--bg-tint-soft` | `rgba(127,179,232,0.15)` / `0.08` | 浅雾蓝强调底 |
| `--glass-blur` | `blur(12px)` | 卡片轻微模糊，保证文字清晰 |
| `--glass-border` | `rgba(255,255,255,0.90)` | 玻璃高光边 |
| `--accent` / `--accent-deep` | `#7FB3E8` / `#5C98D6` | 雾蓝主色 / 按下与强调数字 |
| `--accent-cyan` / `--accent-soft` | `#A6CDF2` / `#BBDDF7` | 浅雾蓝辅助 / 少量点缀 |
| `--text-primary` / `--text-secondary` / `--text-hint` | `#2C3E50` / `#5E7288` / `#8FA2B8` | 深海蓝灰正文 / 次要 / 提示 |
| `--text-on-accent` | `#1A3045` | 雾蓝按钮上的深蓝灰字，对比清晰 |
| `--success` / `--danger` / `--danger-bg` | `#6AA4DE` / `#C97B70` / `rgba(201,123,112,0.14)` | 语义色 |
| `--border` | `rgba(127,179,232,0.22)` | 细分割线 |
| `--shadow-card` | `0 8px 26px rgba(127,179,232,0.16)` | 柔和偏蓝阴影，不厚重 |
| `--ring-track` / `--water-line` / `--bubble` | `rgba(127,179,232,0.22)` / `rgba(255,255,255,0.85)` / `rgba(255,255,255,0.55)` | 环形进度轨道 / 水面波纹 / 气泡 |
| `--glow` | `none` | 浅色不加柔光 |

### 深色 · 深夜冰湖（参考图3，不纯黑）

| 变量 | 值 | 用途 |
|---|---|---|
| `--bg-page` / `--bg-sky` | `#142131` / `#1B2C42` | 深灰蓝湖面底色（禁止纯黑） |
| `--bg-card` | `rgba(34,54,78,0.72)` | 半透明深蓝玻璃卡片 |
| `--bg-card-strong` | `rgba(38,60,86,0.92)` | 强深蓝底（环形内圈、遮罩等） |
| `--glass-blur` | `blur(14px)` | 轻微模糊 |
| `--glass-border` | `rgba(166,205,242,0.28)` | 冰蓝发光描边 |
| `--accent` / `--accent-deep` | `#A6CDF2` / `#C6E2FA` | 浅冰蓝主色 / 强调数字 |
| `--text-primary` / `--text-secondary` / `--text-hint` | `#EAF3FC` / `#A8BDD2` / `#7C94AC` | 浅冰白正文 / 次要 / 提示 |
| `--text-on-accent` | `#14202E` | 浅冰蓝按钮上的深灰蓝字 |
| `--danger` / `--danger-bg` | `#E3A39A` / `rgba(227,163,154,0.16)` | 低饱和柔珊瑚 |
| `--shadow-card` | `0 8px 28px rgba(8,20,36,0.38), 0 0 18px rgba(166,205,242,0.12)` | 柔和偏蓝 + 微光，不重黑 |
| `--glow` | `0 0 14px rgba(166,205,242,0.32)` | 星光 / 进度条少量柔光 |
| `--ring-track` / `--water-line` / `--bubble` | `rgba(166,205,242,0.20)` / `rgba(166,205,242,0.28)` / `rgba(166,205,242,0.18)` | 环形进度轨道 / 水面波纹 / 气泡 |
| `--tabbar-bg` / `--tabbar-color` / `--tabbar-selected` | `#1B2C40` / `#7C94AC` / `#A6CDF2` | 深色 tabBar |

**对比度原则**：两套主题均保证正文与背景对比清晰，绝不出现浅字白底或黑字深底；卡片透明度控制在 0.72–0.80、模糊度 12–14px，文字清晰不发虚。

**禁忌**：纯黑、全屏强渐变、重阴影、大红大绿、高饱和蓝、堆砌雪花或杂乱粒子。

## 2. 主题切换机制（`src/utils/theme.js` + `src/components/ThemeToggle.vue`）

- 右上角放圆形玻璃主题切换按钮（浅色态显示月牙、深色态显示太阳），点击切换并带 0.24s 轻按反馈。
- 选择写入 `localStorage`（H5）与 `uni.setStorageSync`（小程序），`App.vue onLaunch` 调用 `initTheme()` 恢复；首次默认浅色。
- 同步调用 `uni.setBackgroundColor` / `uni.setNavigationBarColor` / `uni.setTabBarStyle` / `uni.setTabBarItem`，使原生页面背景、导航栏与 tabBar 图标（普通态 + 选中态，双主题各一套共 16 个 PNG）随主题切换。
- `setTabBarItem` 的图标路径采用条件编译：H5 用 `/static/tabbar/`（与编译产物一致，避免 404 裂图），小程序用 `static/tabbar/`。
- 每个页面根节点绑定 `:class="themeClass"`，`.page` 设 `background: var(--bg-page)`，确保小程序端背景与 CSS 变量继承生效，杜绝深色模式浅字落浅底。

## 3. 排版

| 层级 | 字号 | 字重 | 颜色 | 用途 |
|---|---|---|---|---|
| 品牌标题 | 28px | 500 | `--text-primary` | 「词落屿」（字距 3px） |
| 英文小标 | 11px | 400 | `--accent-deep` | `Words on the Isle`（字距 2px） |
| 氛围句 | 15px / 12px | 400 | `--text-primary` / `--text-secondary` | `Words beneath the surface.` /「每一个单词，都藏着一座冰山」 |
| 页面标题 | 22px | 500 | `--text-primary` | 记录 / 统计 / 我的 |
| 区块标题 | 16px | 500 | `--text-primary` | 卡片标题 |
| 正文 / 单词释义 | 15px | 400 | `--text-primary` | 词条、释义 |
| 首页示例词 / 单词主显示 | 30–32px | 500 | `--text-primary` | 首页大玻璃卡 / 学习页单词正面 |
| 辅助说明 | 12px | 400 | `--text-secondary` | 音标、耗时、日期 |
| 数字统计 | 18–40px | 500 | `--accent-deep` | 连续天数、正确率、累计 |

- 仅使用 400 与 500 两种字重，不使用粗体或装饰字体；行高 1.6。

## 4. 组件规范

- **玻璃卡片**：`background: var(--bg-card)`，`border: 0.5px solid var(--glass-border)`，`backdrop-filter: var(--glass-blur)`（不支持时优雅降级为半透明纯色），`box-shadow: var(--shadow-card)`，圆角 `--radius-card: 20px`。
- **主按钮**：`background: var(--btn-bg)`（浅色雾蓝渐变 / 深色浅冰蓝渐变），`color: var(--text-on-accent)`，圆角 `999px`（胶囊），高 50px、宽 220px，字 16px/500；按下加深为 `--accent-deep`（0.24s），不做厚重立体按钮。
- **次按钮 / 标签**：浅雾蓝底 `--bg-tint` + `--accent-deep` 文字，圆角 `--radius-pill`。
- **进度条**：轨道 `--bg-tint`，填充 `--accent`，高 6px，圆角 `999px`，深色加 `--glow` 柔光，宽度过渡 0.28s。
- **首页环形进度**：`conic-gradient` 圆环（兜底 `background-color: var(--ring-track)`），内圈 `--bg-card-strong` 镂空，中心显示已点亮百分比；深色加 `--glow` 柔光。
- **单词卡（翻面）**：正面显示单词 30px + 音标 13px +「轻触卡片，潜入词面之下」；背面显示释义、例句（英文例句下方以 11px 更浅次要文字显示 `exampleZh` 中文翻译）、词根/助记（兼容字段，缺失时回退等级标签如 `CET-4 核心`），不改动词库数据结构。采用 CSS 3D `rotateY(180deg)`，0.28s 翻面；点击卡片或「显示释义」按钮均可翻面。
- **结果反馈**：正确用 `--success`，错误用 `--danger`，配简洁文字。

## 5. 图表规范（统计页）

- **近 7 天柱状图**：自绘轻量 CSS，柱色 `--accent`，今日柱 `--accent-deep`，横轴日期，无网格线，仅底部细基线 `--border`；柱高过渡 0.28s。
- **热力图**：近 28 天方块，4 级映射 `0 / 1-4 / 5-9 / ≥10` 到 `--bg-tint-soft`、`--accent-soft`、`--accent-cyan`、`--accent`；今日加 `--accent-deep` 描边；圆角 6px，间距 6px。
- 图例简短，颜色与语义一致，不做花哨渐变。

## 6. 页面要点

| 页面 | 布局要点 |
|---|---|
| 首页（词落屿） | `navigationStyle: custom` 隐藏原生导航栏，仅右上角主题切换（不重复标题）；背景淡蓝白水面波纹 + 少量气泡与星光（深色为深灰蓝湖面）；居中圆形冰山封面（正式素材 `src/static/cover/words-isle.jpg`，即图1，留空回退内置 CSS 水面）；「词落屿」+ `Words on the Isle` + `Words beneath the surface.` +「每一个单词，都藏着一座冰山」；中间大玻璃单词卡（示例词固定 `balance / n. 平衡；余额 / You must keep a balance.`，优先取词库数据 + 右侧 `conic-gradient` 环形进度显示已点亮百分比）；底部大号「开始学习」胶囊按钮 + 规整「今日学习记录」小玻璃卡（记录明细或干净空状态，无裂图） |
| 答题练习 | 顶部进度条 + 计时 + 主题切换；居中大单词卡（3D 翻面）；「显示释义 / 认识 / 不认识」操作；逐词记录耗时与结果 |
| 结算反馈 | 大号正确率 + 总耗时 + 新词/复习数；答错词列表提示「明日重现」；「返回首页」 |
| 记录明细 | 顶部日期横向选择（按天回看）；当天记录列表，显示时间、学习内容、结果徽标、耗时；间距舒展 |
| 统计 | 近 7 天柱状图 + 近 28 天热力图 + 累计学会词数 / 总学习次数 / 总时长 |
| 我的 | 词库条目数、学习说明、云同步开关（默认关）、清空本地数据（二次确认） |

## 7. 封面、装饰与动效

- **封面素材**：图1 圆形浅蓝冰山 `WORDS` 封面已保存为 `src/static/cover/words-isle.jpg`（1240×1244），首页圆形容器（104px）直接引用；`coverImage` 留空时回退内置 CSS 水面星光（径向渐变 + 同心水波 + 星光），深色主题下自动切换为浅冰蓝柔光。
- **水面波纹**：首页背景 3 条纯 CSS 扁椭圆描边（`.water-ripple`），`wave-drift` 11–17s 缓慢移动；页面底部极浅双弧水波（`.page::after`）保持。
- **点缀**：少量气泡（空心柔光圆 `.bubble`）、四角星光（`.sparkle` 纯 CSS 十字柔光），克制不喧宾夺主；禁止雪花、杂乱粒子。
- **动效**：卡片缓慢上浮 `float-up`（0.28s）、单词翻面 `rotateY`（0.28s）、星光轻微闪烁 `star-twinkle`（2.8s 柔循环）、气泡缓慢上浮、水波缓慢移动；交互反馈 0.24–0.28s。
- **交互与适配**：手机端单列居中，桌面端居中最大宽度 480px，大量留白，一屏一个重点；热区 ≥ 44px；空态文案温和。

## 8. UI 参考与 tabBar 图标

- `docs/ui-references/` 存放 3 个极简学习类 UI 参考拆解与线框（色彩、留白、卡片、图表四维度），色调已对齐双主题规范；浅色通透玻璃风参考图2构图、深夜冰湖参考图3质感（仅作风格参考，不整图贴背景）。
- `src/static/tabbar/` 存放 4 项 tabBar 图标 × 浅色（普通 `#93A3B8` / 选中 `#7FB3E8`）与深色（普通 `#7C94AC` / 选中 `#A6CDF2`）共 16 个 PNG，由 `scripts/gen-tabbar-icons.mjs` 生成（81×81 PNG，线性极简风格），主题切换时由 `theme.js` 动态替换。
