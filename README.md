# 词落屿 · Words on the Isle

> Words beneath the surface. 每一个单词，都藏着一座冰山

双主题玻璃风（浅色「通透玻璃风」+ 深色「深夜冰湖」）英语词汇学习小程序，基于 uni-app（Vue3 + Vite）的单仓项目，一次开发同时编译微信小程序与 H5。

## H5 公开网址

- https://ciguang-vocab-44077.app.workbuddy.host/?sharecode=ULIY2Q4HRU
- 直接访问主机名 https://ciguang-vocab-44077.app.workbuddy.host 需携带上述访问参数（`?sharecode=ULIY2Q4HRU`），否则返回 403。

## 双端构建命令

| 命令 | 输出目录 |
|---|---|
| `npm run dev:mp-weixin` | `dist/dev/mp-weixin` |
| `npm run build:mp-weixin` | `dist/build/mp-weixin`（上传体验版使用此目录） |
| `npm run dev:h5` | `dist/dev/h5` |
| `npm run build:h5` | `dist/build/h5` |

微信开发者工具打开项目根目录，`project.config.json` 的 `miniprogramRoot` 已指向 `dist/dev/mp-weixin/`；上传体验版时改用 `dist/build/mp-weixin/`。

`vite.config.js` 与 `manifest.json` 均配置相对路径 `base: './'`、H5 hash 路由，兼容静态托管与「发布为应用」。

## 目录说明

- `src/pages.json`：6 个页面路由与 4 项带图标 tabBar（图标位于 `src/static/tabbar/`）。
- `src/styles/tokens.css`：双主题设计令牌（视觉唯一事实来源，见 `ui-spec.md` §1），通过 `html[data-theme="light"|"dark"]` 与页面主题类切换。
- `src/utils/theme.js` + `src/components/ThemeToggle.vue`：右上角主题切换，选择写入 localStorage 并在刷新后保持，默认浅色；同步导航栏与 tabBar 图标。
- `src/static/cover/words-isle.jpg`：首页圆形冰山封面素材（图1）。
- `src/pages/*`：学习闭环、记录明细、统计与我的页面。
- `src/static/tabbar/`：4 项 × 浅/深双主题 × 2 态共 16 个 tabBar 图标，由 `scripts/gen-tabbar-icons.mjs` 生成。
- `src/data/vocab.json`：331 条 CET-4/通用高频核心词库，含 word/phonetic/meaning/example/level。
- `src/engine/`、`src/storage/`：SRS 1/2/4/7/15 间隔重复与本地持久化；单测见 `scripts/test-*.mjs`。
