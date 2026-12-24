# UI 参考汇总

> 本目录为「调研与 UI 参考」模块产出，作为 `ui-spec.md` 视觉对齐依据；**只借鉴布局与留白思路，不直接照抄任何受版权保护的界面图片、插画或壁纸**。
> 所有线框均为原创结构示意：淡蓝白底 + 雾蓝/冰蓝强调，对齐「词落屿」冰蓝极简学习风，仅表达信息层级与布局节奏。

## 参考清单

| 编号 | 参考对象 | 定位与借鉴重点 | 拆解笔记 | 线框示意 | 可查来源 |
|---|---|---|---|---|---|
| 1 | **Duolingo（多邻国）** | 单屏单任务、顶部进度条、官方"用留白替代强制容器"与克制字号层级 | [ref-1-duolingo.md](./ref-1-duolingo.md) | [ref-1-wireframe.svg](./ref-1-wireframe.svg) | https://www.duolingo.com/ · https://design.duolingo.com/hub/design/ · https://duolingo.ghost.io/core-tabs-redesign/ |
| 2 | **AnkiDroid** | 答案隔离的复习卡、数字列对齐、数据可核对的柱状统计 | [ref-2-ankidroid.md](./ref-2-ankidroid.md) | [ref-2-wireframe.svg](./ref-2-wireframe.svg) | https://ankidroid.org/docs/manual-zh-CN.html · https://github.com/ankidroid/Anki-Android |
| 3 | **不背单词** | 语境例句做主角、低饱和清爽调性、大留白与克制入口 | [ref-3-bbdc.md](./ref-3-bbdc.md) | [ref-3-wireframe.svg](./ref-3-wireframe.svg) | http://bbdc.cn |

> 备选参考（未入三份拆解，仅备查）：墨墨背单词 https://www.maimemo.com/ —— 以抗遗忘曲线与记忆规划著称，但其"单词上限/补签卡"等商业化机制与本项目"不堆功能"定位不符。

## 三份参考的共同结论（对齐 `ui-spec.md`）

| 维度 | 三者的共识 | 本项目令牌落地 |
|---|---|---|
| 色彩 | 浅底为主、强调色统一、语义色克制 | `--bg-page: #F4F8FC`、`--bg-card: #FFFFFF`、`--accent: #7FB3E8`、`--accent-cyan: #A6CDF2`、`--accent-soft: #BBDDF7`、`--danger: #D98C82` |
| 留白 | 单屏聚焦、卡片呼吸感强 | `--space-page: 20px`、`--space-card: 20px`、`--space-gap: 14px`、`--space-section: 28px` |
| 卡片 | 圆角、轻柔阴影、热区大 | `--radius-card: 18px`、`--radius-btn: 14px`、`0.5px solid var(--border)`、`0 8px 24px rgba(127,179,232,0.15)`、主按钮 48px |
| 图表 | 简单柱形 + 数字统计，无花哨渐变 | 近 7 天柱状图（§4）、热力图 4 级、24px/500 `--accent-deep` 数字 |
| 字体 | 层级少、字重克制 | 仅 400/500 两种字重，系统字体 `--font-system`，行高 1.6 |

## 明确不照搬的共性

- 不照搬 Duolingo 的高饱和亮绿、吉祥物、3D 按钮与排行榜/连胜/积分等游戏化旁路。
- 不照搬 AnkiDroid 的四档评分、分钟级间隔、牌组/卡片浏览器与复杂设置。
- 不照搬不背单词的每日壁纸、原声音频、词典浮层、词根专题与词书商城。
- 三份参考均服务于 `spec.md` §4.9 的六个页面与 `agent.md` §3 的「不堆功能」红线：只把 `今日新词 → 复习旧词 → 结算反馈` 做扎实，统计与记录明细为闭环配套。
