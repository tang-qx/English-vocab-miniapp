# English-vocab-miniapp（词落屿 · Words under the surface）

冰蓝极简学习风「冰面下的单词本」，基于 uni-app（Vue3 + Vite）的单仓项目，一次开发同时编译微信小程序与 H5。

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
- `src/styles/tokens.css`：冰蓝设计令牌（视觉唯一事实来源，见 `ui-spec.md` §1）。
- `src/pages/*`：学习闭环、记录明细、统计与我的页面。
- `src/static/tabbar/`：4 项 × 2 态 tabBar 图标，由 `scripts/gen-tabbar-icons.mjs` 生成。
- 首页圆形封面默认使用内置 CSS 冰蓝水面/星光，将 `src/pages/index/index.vue` 的 `coverImage` 填入图片路径即可替换。
