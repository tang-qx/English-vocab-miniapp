# ui-spec.md — 视觉与交互规范

> 风格基调：**冰蓝极简学习风 ·「冰面下的单词本」**。淡蓝白背景、雾蓝强调、冰蓝点缀、大留白、圆角卡片、轻柔阴影、系统字体。意境副标题「Words under the surface」。所有页面与组件遵循本文件，与 `spec.md` 配套。

## 1. 设计令牌（`src/styles/tokens.css`，已冻结）

```css
:root {
  /* 背景 · 冰蓝极简 */
  --bg-page: #F4F8FC;        /* 淡蓝白页面底色 */
  --bg-card: #FFFFFF;        /* 卡片纯白 */
  --bg-tint: #E7F1FC;        /* 浅冰蓝强调底 */
  --bg-tint-soft: #F0F6FD;   /* 更浅的柔和底 */

  /* 强调色 */
  --accent: #7FB3E8;         /* 雾蓝：主色、按钮、进度、正确态 */
  --accent-deep: #6AA4DE;    /* 雾蓝加深：按钮悬停/按下、强调数字 */
  --accent-cyan: #A6CDF2;    /* 浅雾蓝：辅助强调、图表次色 */
  --accent-soft: #BBDDF7;    /* 点缀色（少量）：次级图形、未激活 */

  /* 文字 */
  --text-primary: #2C3E50;   /* 深海蓝灰，非纯黑 */
  --text-secondary: #6B7C93; /* 次要文字 */
  --text-hint: #93A3B8;      /* 提示/占位 */
  --text-on-accent: #FFFFFF; /* 强调色上的文字 */

  /* 语义 */
  --success: #7FB3E8;        /* 答对 */
  --danger: #D98C82;         /* 答错：低饱和柔珊瑚，不刺眼 */
  --danger-bg: #FBEDEA;      /* 答错浅底 */
  --border: #E1ECF7;         /* 细分割线 */

  /* 阴影与圆角 */
  --shadow-card: 0 8px 24px rgba(127, 179, 232, 0.15);
  --radius-card: 18px;       /* 16–20px */
  --radius-btn: 14px;
  --radius-pill: 999px;

  /* 留白 */
  --space-page: 20px;
  --space-card: 20px;
  --space-gap: 14px;
  --space-section: 28px;

  /* 动效时长（0.2–0.3s） */
  --motion-fast: 0.25s;
  --motion-normal: 0.28s;

  /* 字体 */
  --font-system: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", "Microsoft YaHei", sans-serif;
}
```

禁忌：纯黑、重阴影、大红大绿、深蓝背景、高饱和蓝。点缀色 `--accent-soft` 少量使用，保持通透与呼吸感。

## 2. 排版

| 层级 | 字号 | 字重 | 颜色 | 用途 |
|---|---|---|---|---|
| 品牌标题 | 26px | 500 | `--text-primary` | 「词落屿」（字距 2px） |
| 页面标题 | 22px | 500 | `--text-primary` | 记录 / 统计 / 我的 |
| 区块标题 | 16px | 500 | `--text-primary` | 卡片标题 |
| 正文 / 单词释义 | 15px | 400 | `--text-primary` | 词条、释义 |
| 单词主显示 | 28px | 500 | `--text-primary` | 学习页单词主体 |
| 辅助说明 | 12px | 400 | `--text-secondary` | 音标、耗时、日期、副文案 |
| 数字统计 | 24–40px | 500 | `--accent-deep` | 连续天数、正确率、累计 |

- 仅使用 400 与 500 两种字重，不使用粗体或装饰字体。
- 行高 1.6；英文例句可用 `--text-secondary` 略降对比。

## 3. 组件规范

- **卡片**：`background: var(--bg-card)`，`border-radius: var(--radius-card)`（16–20px），`border: 0.5px solid var(--border)`，`box-shadow: var(--shadow-card)`（轻柔阴影）。
- **主按钮**：`background: var(--accent)` 雾蓝填充，白字，`border-radius: var(--radius-btn)`，高度 48px，字 15px/500；悬停/按下加深为 `--accent-deep`（0.25s），不做厚重立体按钮。
- **次按钮 / 标签**：浅冰蓝底 `--bg-tint` + `--accent-deep` 文字，圆角 `--radius-pill`。
- **进度条**：轨道 `--bg-tint`，填充 `--accent`，高度 6px，圆角 `999px`，宽度过渡 0.28s。
- **单词卡**：干净白底大留白居中，单词 28px、音标 12px `--text-secondary`、释义浅冰蓝底展开、例句 `--bg-tint-soft`；切词带缓慢上浮（0.28s），单词显示带翻面动效（0.28s）。
- **结果反馈**：正确用 `--success`（雾蓝），错误用 `--danger`（柔和陶土），配简洁文字，不弹复杂动效。

## 4. 图表规范（统计页）

- **近 7 天柱状图**：自绘轻量 CSS，柱色 `--accent`，今日柱 `--accent-deep`；横轴为日期，纵轴为学习词数；无网格线，仅底部细基线 `--border`；柱高过渡 0.28s。
- **热力图**：近 28 天方块，按当日学习量分 4 级：0 = `--bg-tint-soft`、1-4 = `--accent-soft`、5-9 = `--accent-cyan`、≥10 = `--accent`；今日加 `--accent-deep` 描边；圆角 6px，间距 6px。
- 图例简短，颜色与语义一致，不做花哨渐变。

## 5. 页面要点

| 页面 | 布局要点 |
|---|---|
| 首页（词落屿） | 圆形冰蓝水面/星光封面（预留 `coverImage` 可替换路径）+「词落屿」+「Words under the surface」+ 连续天数胶囊；今日新词/待复习/已掌握三卡；今日进度说明；底部主按钮「开始今日学习」 |
| 答题练习 | 顶部进度条 + 计时；居中大单词卡（干净背景、翻面动效）；「显示释义 / 认识 / 不认识」操作；逐词记录耗时与结果 |
| 结算反馈 | 大号正确率 + 总耗时 + 新词/复习数；答错词列表提示「明日重现」；「返回首页」 |
| 记录明细 | 顶部日期横向选择（可按天回看）；当天记录列表，每条显示时间、学习内容、结果徽标、耗时；间距舒展 |
| 统计 | 近 7 天柱状图 + 近 28 天热力图 + 累计学会词数 / 总学习次数 / 总时长 |
| 我的 | 词库条目数、云同步开关（默认关，标注「可选」）、清空本地数据（二次确认） |

## 6. 装饰与动效

- **封面**：首页圆形冰蓝水面（径向渐变 `#FFFFFF → #E7F1FC → #BBDDF7`）+ 3 圈同心水波 + 4 颗小星光轻微闪烁；`coverImage` 留空时用内置 CSS，填入图片路径后无缝替换。
- **水波**：页面底部极浅双弧水波（`.page::after`，`--accent-soft` 透明度 0.16），纯 CSS 双端兼容。
- **点缀**：很淡的圆形、水波纹、小星光，少量克制，不喧宾夺主。
- **动效**（均控制在 0.2–0.3s）：卡片缓慢上浮 `float-up`（0.28s）、单词翻面 `word-flip`（0.28s）、星光轻微闪烁 `star-twinkle`（2.4s 循环、单次明暗柔和）。
- **交互与适配**：单手优先，热区 ≥ 44px；H5 宽屏内容居中最大宽度 480px，小程序全宽自适应；空态文案温和，不显示报错式红字。

## 7. UI 参考与 tabBar 图标

- `docs/ui-references/` 存放 3 个极简学习类 UI 参考拆解与线框（色彩、留白、卡片、图表四维度），色调已统一对齐本冰蓝主题，仅作视觉对齐依据，不照抄布局。
- `src/static/tabbar/` 存放 4 项 tabBar 图标（今日学习/记录/统计/我的）× 普通态 `#93A3B8` 与选中态 `#7FB3E8`，由 `scripts/gen-tabbar-icons.mjs` 生成（81×81 PNG，线性极简风格），`pages.json` 已配置。
