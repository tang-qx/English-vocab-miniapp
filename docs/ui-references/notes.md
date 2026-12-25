# 图1 / 图2 / 图3 借鉴点说明

> 本文件基于同目录 `README.md` 与三张参考原图（`ref1.png`、`ref2.png`、`ref3.png`）整理，作为 `ui-spec.md` 视觉对齐的补充说明。
> **声明**：只借鉴构图、留白、色彩气质与组件层级，不照抄任何受版权保护的界面图片、插画或壁纸；参考原图仅保存在 `docs/ui-references/`，不进入 `src/static`、不打进 `dist/build/mp-weixin`。实际铺底背景由 `scripts/make-scene-assets.py` 去除原图 UI 后重建，界面由真实 DOM 组件渲染。

## 1. 三张参考原图与借鉴点

### 图1 `ref1.png` — 圆形浅蓝冰山 `WORDS` 封面

| 项目 | 内容 |
|---|---|
| 原图定位 | 圆形浅蓝冰山封面（带 `WORDS` 字样与水面反光） |
| 借鉴点 | ① 圆形裁切 + 浅蓝低饱和冰山，作为页面唯一视觉锚点；② 冰山水面上下分层，呼应「每一个单词，都藏着一座冰山」；③ 留白充足，不与文字争抢 |
| 项目落地 | 生成 `src/static/isle-icon.jpg`（1240×1244），首页顶部居中圆形封面（移动 84px / 桌面 100px），H5 通过 Vite 资源引用；浅色主题直接显示，深色主题由底图真实冰山承接 |
| 不照搬点 | 不把封面当整页壁纸；不做每日更换壁纸；不在封面叠加额外装饰或文字 |
| 相关文件 | `src/pages/index/index.vue`、`ui-spec.md` §6/§7 |

### 图2 `ref2.png` — 浅色「通透玻璃风」首页

| 项目 | 内容 |
|---|---|
| 原图定位 | 浅色首页构图：淡蓝白天空 + 底部柔和波纹 + 居中封面与四行文案 + 宽幅玻璃单词卡（`balance` + 右侧环形进度）+ 底部胶囊按钮 |
| 借鉴点 | ① 淡蓝白低饱和天空到水面的平滑过渡，不刺眼、不发黄；② 玻璃卡居中、留白宽松、文字深蓝灰且对比清晰；③ 主操作只有一个胶囊按钮（「开始学习」），一屏一个重点；④ 底部水波纹「清楚但柔和」，衬托通透感 |
| 项目落地 | `bg-light.jpg`（1920×1020，淡蓝白天空 + 底部真实水波残差重建 + 远山冰山层次，150~350KB）；首页 `.scene` 全屏铺底；玻璃卡半透明白 + 轻模糊 + 白/冰蓝高光边 + 柔和偏蓝阴影；按钮雾蓝胶囊 50px；移动端单列、桌面端居中上限 520px/540px |
| 不照搬点 | 不整图贴原图（原图 UI 区域已擦除重建）；不做强渐变、高饱和蓝、重阴影；不复制原图虚拟卡片文字，卡片内容取真实词库 `balance` + 真实进度 |
| 相关文件 | `scripts/make-scene-assets.py`（`make_light`）、`src/styles/tokens.css`、`src/pages/index/index.vue` |

### 图3 `ref3.png` — 深色「深夜冰湖」首页

| 项目 | 内容 |
|---|---|
| 原图定位 | 深色首页参考：深灰蓝夜空 / 湖面 + 漂浮冰山与倒影 + 冰蓝发光玻璃卡 + 竖向发光进度条（非纯黑） |
| 借鉴点 | ① 深灰蓝而非纯黑，安静有呼吸感；② 冰山与水面倒影构成纵深，星光稀疏克制；③ 玻璃卡细冰蓝亮边 + 内微光，文字浅冰白清晰；④ 右侧竖向发光进度条作为深色专属进度表达 |
| 项目落地 | `bg-dark.jpg`（1920×964，连续深灰蓝夜湖整屏重建：夜空 `rgb(46,62,87)` → 地平线雾光 `rgb(70,110,146)` → 入水暗带 `rgb(32,54,86)`，叠加极低幅柔光/颗粒/稀疏星点）；深色玻璃卡冰蓝发光描边与微光；竖向柔光进度条；冰白蓝胶囊按钮；`src/static/theme/moon.png` / `sun.png` 双主题切换图标 |
| 不照搬点 | 不用纯黑底、不加大面积强光晕或重阴影；不整图贴原图（旧展示窗框、标题、按钮、进度条已去除重建）；深色底图不带原图 UI 元素与旧字样 |
| 相关文件 | `scripts/make-scene-assets.py`（`make_dark`）、`src/styles/tokens.css`、`src/pages/index/index.vue` |

> 备注：最终 `bg-dark.jpg` 以同风格最新深色参考（用户在开发中提供的更新版）按 `make_dark()` 流程重建为无接缝连续夜湖；`docs/ui-references/ref3.png` 作为早期深色参考归档保留，不参与小程序打包。

## 2. 三个公开产品参考（摘自 `README.md`）

| 编号 | 参考对象 | 定位与借鉴重点 | 拆解笔记 | 线框示意 | 可查来源 |
|---|---|---|---|---|---|
| 1 | **Duolingo（多邻国）** | 单屏单任务、顶部进度条、用留白替代强制容器、克制字号层级 | [ref-1-duolingo.md](./ref-1-duolingo.md) | [ref-1-wireframe.svg](./ref-1-wireframe.svg) | https://www.duolingo.com/ · https://design.duolingo.com/hub/design/ · https://duolingo.ghost.io/core-tabs-redesign/ |
| 2 | **AnkiDroid** | 答案隔离的复习卡、数字列对齐、数据可核对的柱状统计 | [ref-2-ankidroid.md](./ref-2-ankidroid.md) | [ref-2-wireframe.svg](./ref-2-wireframe.svg) | https://ankidroid.org/docs/manual-zh-CN.html · https://github.com/ankidroid/Anki-Android |
| 3 | **不背单词** | 语境例句做主角、低饱和清爽调性、大留白与克制入口 | [ref-3-bbdc.md](./ref-3-bbdc.md) | [ref-3-wireframe.svg](./ref-3-wireframe.svg) | http://bbdc.cn |

> 备选参考（未入三份拆解，仅备查）：墨墨背单词 https://www.maimemo.com/ —— 以抗遗忘曲线与记忆规划著称，但其「单词上限 / 补签卡」等商业化机制与本项目「不堆功能」定位不符。

## 3. 三份拆解的共同结论（对齐 `ui-spec.md`）

| 维度 | 三者的共识 | 本项目令牌落地（浅色 / 深色） |
|---|---|---|
| 色彩 | 浅底为主、强调色统一、语义色克制 | 浅色 `--bg-page: #EEF5FC`、`--accent: #7FB3E8`、`--danger: #C97B70`；深色 `--bg-page: #142131`、`--accent: #A6CDF2`、`--danger: #E3A39A` |
| 留白 | 单屏聚焦、卡片呼吸感强 | `--space-page: 20px`、`--space-card: 20px`、`--space-gap: 14px`、`--space-section: 28px` |
| 卡片 | 圆角、半透明玻璃、轻柔阴影、热区大 | `--radius-card: 20px`、`--radius-btn: 14px`、`--glass-blur: blur(12–14px)`、`--glass-border`、`--shadow-card`、主按钮 48–50px |
| 图表 | 简单柱形 + 数字统计，无花哨渐变 | 近 7 天柱状图（`StatBarChart.vue`）、热力图 4 级（`Heatmap.vue`）、24px/500 `--accent-deep` 数字 |
| 字体 | 层级少、字重克制 | 仅 400/500 两种字重，系统字体 `--font-system`，行高 1.6 |

## 4. 明确不照搬的共性

- 不照搬 Duolingo 的高饱和亮绿、吉祥物、3D 按钮与排行榜 / 连胜 / 积分等游戏化旁路。
- 不照搬 AnkiDroid 的四档评分、分钟级间隔、牌组 / 卡片浏览器与复杂设置。
- 不照搬不背单词的每日壁纸、原声音频、词典浮层、词根专题与词书商城（注：本项目仅新增单词发音按钮，使用公开有道发音接口，不引入跟读/听写题型）。
- 三份参考均服务于 `spec.md` §4.9 的六个页面与 `agent.md` §3「不堆功能」红线：只把 `今日新词 → 复习旧词 → 结算反馈` 做扎实，统计与记录明细为闭环配套。

## 5. 本目录文件清单

| 文件 | 用途 |
|---|---|
| `README.md` | UI 参考汇总（原始版） |
| `notes.md` | 本文件：图1 / 图2 / 图3 借鉴点与不照搬清单 |
| `ref1.png` / `ref2.png` / `ref3.png` | 三张参考原图（仅归档于此，不入小程序包） |
| `ref-1-duolingo.md` / `ref-2-ankidroid.md` / `ref-3-bbdc.md` | 三个公开产品的拆解笔记（色彩/留白/卡片/图表/借鉴点/不照搬点） |
| `ref-1-wireframe.svg` / `ref-2-wireframe.svg` / `ref-3-wireframe.svg` | 原创结构线框示意 |
