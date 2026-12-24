# ui-spec.md — 视觉与交互规范

> 风格基调：一眼舒服的极简清爽风。暖白背景、柔和墨绿/青色强调、大留白、圆角卡片、系统字体。所有页面与组件遵循本文件，与 `spec.md` 配套。

## 1. 设计令牌（`src/styles/tokens.css`，已冻结）

```css
:root {
  /* 背景 */
  --bg-page: #FAF9F5;        /* 暖白页面底色 */
  --bg-card: #FFFFFF;        /* 卡片纯白 */
  --bg-tint: #EAF3EF;        /* 浅墨绿强调底 */
  --bg-tint-soft: #F3F7F5;   /* 更浅的柔和底 */

  /* 强调色 */
  --accent: #2E6B5E;         /* 柔和墨绿：主按钮、进度、正确态 */
  --accent-cyan: #5BA89A;    /* 青色：辅助强调、图表次色 */
  --accent-soft: #9CC7BD;    /* 浅青：次级图形、未激活 */

  /* 文字 */
  --text-primary: #26332F;   /* 主文字（深墨灰，非纯黑） */
  --text-secondary: #6B7A74; /* 次要文字 */
  --text-hint: #9AA6A0;      /* 提示/占位 */
  --text-on-accent: #FFFFFF; /* 强调色上的文字 */

  /* 语义 */
  --success: #2E6B5E;        /* 答对 */
  --danger: #C86B5B;         /* 答错（柔和陶土，不刺眼） */
  --border: #E8E6DF;         /* 细分割线 */

  /* 圆角 */
  --radius-card: 16px;
  --radius-btn: 12px;
  --radius-pill: 999px;

  /* 留白 */
  --space-page: 20px;        /* 页面左右边距 */
  --space-card: 20px;        /* 卡片内边距 */
  --space-gap: 14px;         /* 卡片间距 */
  --space-section: 28px;     /* 区块间距 */

  /* 字体 */
  --font-system: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", "Microsoft YaHei", sans-serif;
}
```

## 2. 排版

| 层级 | 字号 | 字重 | 颜色 | 用途 |
|---|---|---|---|---|
| 页面标题 | 22px | 500 | `--text-primary` | 首页问候、页面大标题 |
| 区块标题 | 16px | 500 | `--text-primary` | 卡片标题 |
| 正文 / 单词 | 15px | 400 | `--text-primary` | 词条、释义 |
| 单词主显示 | 28px | 500 | `--text-primary` | 学习页单词主体 |
| 辅助说明 | 12px | 400 | `--text-secondary` | 音标、耗时、日期 |
| 数字统计 | 24px | 500 | `--accent` | 连续天数、正确率 |

- 仅使用 400 与 500 两种字重，不使用粗体或装饰字体。
- 行高 1.6；英文例句可用 `--text-secondary` 略降对比。

## 3. 组件规范

- **卡片**：`background: var(--bg-card)`，`border-radius: var(--radius-card)`，`border: 0.5px solid var(--border)`，无重阴影（必要时仅极淡 `0 2px 8px rgba(38,51,47,.04)`）。
- **主按钮**：`background: var(--accent)`，白字，`border-radius: var(--radius-btn)`，高度 48px，字 15px/500；按下态轻微缩放或降亮。
- **次按钮 / 标签**：浅墨绿底 `--bg-tint` + `--accent` 文字，圆角 `--radius-pill`。
- **进度条**：轨道 `--bg-tint`，填充 `--accent`，高度 6px，圆角 `999px`。
- **单词卡**：大留白居中，单词 28px、音标 12px `--text-secondary`、释义卡片展开、例句浅底 `--bg-tint-soft`。
- **结果反馈**：正确用 `--success`，错误用 `--danger`，配简洁文字，不弹复杂动效。

## 4. 图表规范（统计页）

- **近 7 天柱状图**：自绘轻量 SVG/CSS，柱色 `--accent`，今日柱 `--accent-cyan`；横轴为日期（周一~周日或 MM-DD），纵轴为学习词数；无网格线，仅底部细基线 `--border`。
- **热力图**：近 7 天（或扩展近 4 周）方块，按当日学习量分 4 级：0 = `--bg-tint-soft`、1-4 = `--accent-soft`、5-9 = `--accent-cyan`、≥10 = `--accent`；圆角 6px，间距 6px。
- 图例简短，颜色与语义一致，不做花哨渐变。

## 5. 页面要点

| 页面 | 布局要点 |
|---|---|
| 今日学习 | 顶部问候 + 连续天数大数字；三张小卡（今日新词 / 待复习 / 已掌握）；底部主按钮「开始今日学习」 |
| 答题练习 | 顶部进度条 + 计时；居中单词卡；「显示释义 / 认识 / 不认识」操作；逐词记录耗时与结果 |
| 结算反馈 | 大号正确率 + 总耗时 + 新词/复习数；答错词列表提示「明日重现」；「返回首页」 |
| 记录明细 | 顶部日期横向选择（可按天回看）；当天记录列表，每条显示时间、学习内容、结果徽标、耗时 |
| 统计 | 近 7 天柱状图 + 热力图 + 累计学会词数 / 总学习次数 / 总时长 |
| 我的 | 词库条目数、云同步开关（默认关，标注「可选」）、清空本地数据（二次确认） |

## 6. 交互与适配

- 单手优先：主要操作落在屏幕下半区；点击热区 ≥ 44px。
- 响应式：H5 宽屏时内容居中，最大宽度 480px，两侧留白，避免拉伸；小程序端全宽自适应。
- 无复杂转场动画；页面切换用平台默认，节流且稳定。
- 状态空态文案温和（如「今天还没有学习记录，开始第一个词吧」），不显示报错式红字。

## 7. UI 参考

`docs/ui-references/` 存放 3 个极简学习类 UI 参考截图及拆解笔记（色彩、留白、卡片、图表四维度），作为视觉对齐依据，不直接照抄布局。
