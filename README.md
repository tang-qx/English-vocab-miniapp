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
- `src/config/cloud.js`：可选云同步环境 ID 配置（默认空字符串，不填 AppSecret）。

## 云同步（可选）

本地存储始终是唯一可靠数据源；云同步为可选开关 + 预留接口，首版不打通，任何异常静默降级本地，不阻塞学习闭环。

**如何配置（仅在需要跨设备同步时操作）：**

1. 在微信开发者工具中开通云开发并创建环境，取得公开的环境 ID（形如 `env-xxxxxxxx`）。
2. 在 `src/config/cloud.js` 中把 `CLOUD_ENV_ID` 从空字符串 `''` 改为该真实环境 ID —— 只需填环境 ID，**不要写 AppSecret / API Key / token**。
3. 如需对接同步逻辑，将占位云函数 `cloudfunctions/syncData/` 上传部署（`project.config.json` 已配置 `cloudfunctionRoot: "cloudfunctions/"`），并在 `src/storage/cloudSync.js` 的 `push` / `pull` 预留 hook 中接入 `uni.cloud.callFunction`；首版仍返回 `{ ok: true, skipped: 'stub' }`。
4. 重新执行 `npm run build:mp-weixin`，导入 `dist/build/mp-weixin`；「我的 → 云同步」开关仅在已配置真实环境 ID 时生效。

**空 ID / 占位 ID 自动降级：**

- `CLOUD_ENV_ID` 默认为空 `''`；为空或占位值（如 `your-env-id`、`TODO`、`placeholder`、`change-me`、`xxx`）时 `isCloudSyncAvailable()` 返回 `false`，云同步自动关闭。
- 此时 `cloudSync.isEnabled()` / `setEnabled(true)` 均返回 `false`，`push()` / `pull()` 返回 `{ ok: true, skipped: 'disabled' }`：不报错、不发起云请求、不弹窗，学习、记录、统计与主题全部照常只读写本机。
- H5 端不接入微信云开发，无论环境 ID 是否填写，`isCloudSyncAvailable()` 恒为 `false`，继续走 `localStorage`，H5 功能完全不受影响。
- 云端调用异常或不可用时静默返回 `{ ok: false, skipped: 'error' }`，本地学习数据保持不变，仍可正常完成学习闭环（单测见 `scripts/test-storage.mjs`）。

**安全约定：** 只把公开环境 ID 写入 `src/config/cloud.js`；AppSecret、`.env`、`.env.local`、`*.key`、`project.private.config.json` 与 `cloudfunctions/*/node_modules/` 一律不入库，`.gitignore` 已覆盖。
