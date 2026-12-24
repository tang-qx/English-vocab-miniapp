# UI 参考汇总

> 本目录为「调研与 UI 参考」模块产出，作为 `ui-spec.md` 视觉对齐依据；**只借鉴布局与留白思路，不直接照抄任何受版权保护的界面图片、插画或壁纸**。
> 所有线框均为原创结构示意：淡蓝白底 + 雾蓝/冰蓝强调，对齐「词落屿」双主题玻璃风，仅表达信息层级与布局节奏。

## 参考清单

| 编号 | 参考对象 | 定位与借鉴重点 | 拆解笔记 | 线框示意 | 可查来源 |
|---|---|---|---|---|---|
| 1 | **Duolingo（多邻国）** | 单屏单任务、顶部进度条、官方"用留白替代强制容器"与克制字号层级 | [ref-1-duolingo.md](./ref-1-duolingo.md) | [ref-1-wireframe.svg](./ref-1-wireframe.svg) | https://www.duolingo.com/ · https://design.duolingo.com/hub/design/ · https://duolingo.ghost.io/core-tabs-redesign/ |
| 2 | **AnkiDroid** | 答案隔离的复习卡、数字列对齐、数据可核对的柱状统计 | [ref-2-ankidroid.md](./ref-2-ankidroid.md) | [ref-2-wireframe.svg](./ref-2-wireframe.svg) | https://ankidroid.org/docs/manual-zh-CN.html · https://github.com/ankidroid/Anki-Android |
| 3 | **不背单词** | 语境例句做主角、低饱和清爽调性、大留白与克制入口 | [ref-3-bbdc.md](./ref-3-bbdc.md) | [ref-3-wireframe.svg](./ref-3-wireframe.svg) | http://bbdc.cn |

> 备选参考（未入三份拆解，仅备查）：墨墨背单词 https://www.maimemo.com/ —— 以抗遗忘曲线与记忆规划著称，但其"单词上限/补签卡"等商业化机制与本项目"不堆功能"定位不符。

## 双主题视觉参考（本项目自定）

除上述三个公开产品参考外，本项目另有两张风格参考用于确立双主题气质（仅作风格依据，不整图贴背景）：

| 主题 | 气质 | 令牌落地（见 `ui-spec.md` §1） |
|---|---|---|
| 浅色 · 通透玻璃风 | 淡蓝白水面 + 半透明白卡 + 轻雾蓝柔光阴影、安静通透 | `--bg-page: #EEF5FC`、`--bg-card: rgba(255,255,255,0.80)`、`--glass-blur: blur(16px)`、`--accent: #7FB3E8` |
| 深色 · 深夜冰湖 | 深灰蓝非纯黑 + 半透明深蓝卡 + 浅冰蓝柔光、静谧有呼吸感 | `--bg-page: #142131`、`--bg-card: rgba(34,54,78,0.72)`、`--accent: #A6CDF2`、`--glow: 0 0 14px rgba(166,205,242,0.32)` |

首页圆形封面直接采用圆形浅蓝冰山 `WORDS` 素材 `src/static/cover/words-isle.jpg`（项目正式封面图）。

## 三份参考的共同结论（对齐 `ui-spec.md`）

| 维度 | 三者的共识 | 本项目令牌落地（浅色 / 深色） |
|---|---|---|
| 色彩 | 浅底为主、强调色统一、语义色克制 | 浅色 `--bg-page: #EEF5FC`、`--accent: #7FB3E8`、`--danger: #C97B70`；深色 `--bg-page: #142131`、`--accent: #A6CDF2`、`--danger: #E3A39A` |
| 留白 | 单屏聚焦、卡片呼吸感强 | `--space-page: 20px`、`--space-card: 20px`、`--space-gap: 14px`、`--space-section: 28px` |
| 卡片 | 圆角、半透明玻璃、轻柔阴影、热区大 | `--radius-card: 20px`、`--radius-btn: 14px`、`--glass-blur: blur(16px)`、`--glass-border`、`--shadow-card`、主按钮 48px |
| 图表 | 简单柱形 + 数字统计，无花哨渐变 | 近 7 天柱状图（§5）、热力图 4 级、24px/500 `--accent-deep` 数字 |
| 字体 | 层级少、字重克制 | 仅 400/500 两种字重，系统字体 `--font-system`，行高 1.6 |

## 明确不照搬的共性

- 不照搬 Duolingo 的高饱和亮绿、吉祥物、3D 按钮与排行榜/连胜/积分等游戏化旁路。
- 不照搬 AnkiDroid 的四档评分、分钟级间隔、牌组/卡片浏览器与复杂设置。
- 不照搬不背单词的每日壁纸、原声音频、词典浮层、词根专题与词书商城。
- 三份参考均服务于 `spec.md` §4.9 的六个页面与 `agent.md` §3 的「不堆功能」红线：只把 `今日新词 → 复习旧词 → 结算反馈` 做扎实，统计与记录明细为闭环配套。
