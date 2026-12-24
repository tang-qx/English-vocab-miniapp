# English-vocab-miniapp（词光 · 英语词汇）

基于 uni-app（Vue3 + Vite）的单仓项目，一次开发同时编译微信小程序与 H5。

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

- `src/pages.json`：冻结的 6 个页面路由与 4 项 tabBar（当前为纯文字 tabBar，图标资源后续补充）。
- `src/styles/tokens.css`：设计令牌（视觉唯一事实来源，见 `ui-spec.md` §1）。
- `src/pages/*`：Wave 1 最小占位页，Wave 2 填充真实业务内容。
- 旧 `miniprogram/` 与 `cloudfunctions/` 目录暂保留（迁移收尾由总控统一清理），不要直接编辑旧模板页面。
