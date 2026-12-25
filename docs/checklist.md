# docs/checklist.md — 交付加分项核对清单

> 用途：逐项核对作业硬性要求与加分项，每项均给出**可复核的证据路径**。「证据路径」均为仓库内相对路径（`dist/` 为本地构建产物，不入库但可按 README 命令复现）。
> 最近核对：2026-12-26（Wave 20），对应 `main` 分支。

## 1. 加分项逐项核对

| # | 加分项 | 状态 | 证据路径 / 说明 |
|---|---|---|---|
| 1 | **双入口**（小程序 + 公开 H5） | ✅ H5 已上线；✅ 小程序产物完备；⏳ 体验版待人工上传 | 公开 H5：`README.md`「H5 公开网址」`https://ciguang-vocab-44077.app.workbuddy.host/?sharecode=ULIY2Q4HRU`（带 sharecode 返回 200，不带返回 403）；构建命令 `README.md`「双端构建命令」、`spec.md` §5；小程序构建 `dist/build/mp-weixin`（约 706KB < 2MB）、`project.config.json`、`src/manifest.json`；体验版上传步骤见 `state.md` §7（需微信开发者工具人工操作） |
| 2 | **10 张截图** | ✅ 10/10 | `docs/screenshots/`：`01-home-light-mobile.png`、`02-home-dark-mobile.png`、`03-study-front-light.png`、`04-study-back-light.png`、`05-result-light.png`、`06-records-light.png`、`07-stats-light.png`、`08-profile-light.png`、`09-home-light-desktop.png`、`10-home-dark-desktop.png`（由 `dist/build/h5` 实测流程截取：开始学习→答完 10 词→结算→记录→统计→我的） |
| 3 | **331 词独立 JSON**（音标/释义/例句/例句译文/等级） | ✅ | `src/data/vocab.json`（331 条，`level` 全为 `cet4`，`exampleZh` 331/331 含汉字）；校验脚本 `scripts/validate-vocab.mjs`；`spec.md` §4.1；`node scripts/validate-vocab.mjs` 输出「校验通过：无错误」 |
| 4 | **学习闭环**（今日新词→复习旧词→结算反馈） | ✅ | `src/pages/index/index.vue`（今日新词/待复习/开始学习）、`src/pages/study/study.vue`（逐词计时、认识/不认识）、`src/pages/result/result.vue`（正确率/耗时/答错词明日重现）；引擎 `src/engine/session.js`（`planSession` / `settleSession`）；`spec.md` §4.5/§4.8/§4.9；H5 完整闭环已实测（`state.md` Wave 19） |
| 5 | **间隔重复 SRS**（1/2/4/7/15 天 + 答错次日重现） | ✅ | `src/engine/srs.js`（`INTERVALS = [1,2,4,7,15]`、`nextProgress`、`isDue`）；`spec.md` §4.3；单测 `scripts/test-engine.mjs`（阶梯、封顶、答错次日重现、planSession 截断、settleSession 字段） |
| 6 | **本地持久化独立可靠** | ✅ | `src/storage/adapter.js`（完整 uni → 小程序 `wx` → H5 `localStorage` → 测试内存回退）、`src/storage/repository.js`（`ev_progress`/`ev_records`/`ev_summaries`/`ev_settings`/`ev_meta`）；`scripts/test-storage.mjs`（含「重新创建仓储实例仍读到既有记录」「H5 回退 localStorage」）；`state.md` Wave 19 实测切页/刷新记录仍在 |
| 7 | **记录字段齐全**（时间 / 学习内容 / 结果 / 耗时 + 按天回看） | ✅ | 契约 `spec.md` §4.4（`timestamp`、`dayKey`、`mode`、`wordId`、`word`、`content`、`result`、`durationMs`）；生成 `src/engine/session.js`；明细页 `src/pages/records/records.vue`（日期横向选择、时间/内容/结果徽标/耗时）；单测 `scripts/test-engine.mjs`、`scripts/test-storage.mjs` |
| 8 | **使用痕迹**（连续天数 / 进度 / 今日记录入口） | ✅ | `src/pages/index/index.vue`（连续天数胶囊、环形进度、今日学习记录入口）；`src/storage/repository.js`（`getMeta` / `getDailySummaries` / `getProgress`）；`src/pages/stats/stats.vue`（累计学会词数 / 总学习次数 / 总时长）；`docs/screenshots/01-home-light-mobile.png` |
| 9 | **近 7 天柱状图 + 热力图** | ✅ | `src/components/StatBarChart.vue`（近 7 天柱状图，今日柱加深）；`src/components/Heatmap.vue`（近 28 天 4 级热力图 + 今日描边）；`src/pages/stats/stats.vue`；`ui-spec.md` §5；`docs/screenshots/07-stats-light.png` |
| 10 | **学习方法调研**（3 种方法对比） | ✅ | 完整原文 `docs/research/learning-methods.md`（SRS / 词根词缀与语义场 / 语境例句+主动回忆，含依据、优缺点、落地建议与文献）；汇总索引 `docs/research.md` |
| 11 | **3 个 UI 参考**（拆解 + 线框 + 图） | ✅ | `docs/ui-references/README.md`（汇总）；拆解 `ref-1-duolingo.md`、`ref-2-ankidroid.md`、`ref-3-bbdc.md`；线框 `ref-1-wireframe.svg`、`ref-2-wireframe.svg`、`ref-3-wireframe.svg`；参考原图 `ref1.png`、`ref2.png`、`ref3.png`；借图点 `docs/ui-references/notes.md` |
| 12 | **四份过程文档** | ✅ | `agent.md`（工作规则/红线/验收）、`spec.md`（冻结契约 v1.2.0）、`ui-spec.md`（视觉与交互规范）、`state.md`（执行波次/commit 索引/worktree 记录/验收核对） |
| 13 | **GitHub 清晰提交** | ✅ | 仓库 `https://github.com/tang-qx/English-vocab-miniapp.git`；`main` 分支 Conventional Commits 提交记录（`git log --oneline`）；`state.md`「Commit 索引」逐条对应 Wave 0–20；本地与 `origin/main` 已同步 |
| 14 | **多 agent + git worktree 协作** | ✅ | `state.md` §3「模块与分支进度」、§6「Worktree 记录」；实际 worktree：`D:\english-vocab-wt\data-engine`(`feat/data-engine`)、`docs-research`(`docs/research`)、`pages-ui`(`feat/pages-ui`)、`scaffold`(`feat/scaffold`)、`storage-sync`(`feat/storage-sync`)；各分支 `--no-ff` 合并回 `main`（合并提交见 `state.md` Commit 索引） |
| 15 | **云同步可选降级** | ✅ | `src/storage/cloudSync.js`（默认关闭、`push/pull` 未启用返回 `{ ok:true, skipped:'disabled' }`、异常静默返回不抛出）；占位云函数 `cloudfunctions/syncData/`；`src/pages/profile/profile.vue` 云同步开关默认关；单测 `scripts/test-storage.mjs`「cloudSync：默认关闭、push/pull skipped 且绝不抛错」；`spec.md` §4.7 |
| 16 | **上架预留说明** | ✅ | 见下方 §2「上架预留说明」（体验版上传步骤、主包体积、域名白名单、隐私与权限、云函数占位、后续上架注意点） |

## 2. 上架预留说明

1. **小程序体验版 / 正式版上传**
   - 用微信开发者工具导入项目根目录或 `dist/build/mp-weixin`（`project.config.json` 的 `miniprogramRoot` 已指向构建目录，`appid: wx4cbfcac5315dc680` 为公开标识，非密钥）。
   - 上传前执行 `npm.cmd run build:mp-weixin`；主包体积约 **706KB（< 2MB 上限）**，无需分包。
   - 在微信公众平台「版本管理」设为体验版并添加体验成员；正式上架需补齐小程序类目（教育 > 单词学习类）、隐私保护指引与用户协议后再提交审核。
2. **合法域名与网络请求**
   - 单词发音使用公开接口 `https://dict.youdao.com/dictvoice?audio=<word>&type=2`，需在公众平台「开发管理 → 开发设置 → 服务器域名」的 `downloadFile` 合法域名中加入 `https://dict.youdao.com`（已由用户配置）；音频通过 `uni.createInnerAudioContext()` 播放，失败静默降级不阻塞答题。
   - 除发音外无其它外网请求；云同步首版未打通，不依赖额外域名。
3. **云开发 / 云函数预留**
   - `cloudfunctions/syncData/` 仅保留占位 `index.js` / `config.json` / `package.json`，`project.config.json` 已配置 `cloudfunctionRoot`；后续如需跨端同步，可在 `src/storage/cloudSync.js` 的 `push/pull` 预留 hook 接入，不改变本地优先架构。
4. **本地存储与版本兼容**
   - 所有数据落本机（H5 `localStorage` / 小程序 `wx.setStorageSync`），键前缀 `ev_`、主题键 `ciluoyu_theme`；上架后如调整数据结构需兼容旧键，不得静默清空用户记录。
   - 「我的 → 清空本地数据」已有二次确认；「我的 → 云同步」默认关闭。
5. **隐私与权限**
   - 不采集手机号、定位、相册、通讯录等个人信息；无登录、无支付、无第三方统计 SDK；无需申请额外权限接口。
   - 仓库不含 `project.private.config.json`、`.env*`、`*.key`、AppSecret 等私有配置（`.gitignore` 已覆盖）。
6. **H5 入口**
   - 公开 H5 通过「发布为应用」托管，分享链接必须带 `?sharecode=...`（见 `README.md`），未带参数返回 403；本地存储按设备隔离，与小程序数据各自独立（`spec.md` §5、`state.md` §8）。
7. **素材与版权**
   - 参考原图仅归档在 `docs/ui-references/ref1~3.png`，不打进 `src/static` / `dist/build/mp-weixin`；运行时素材为去 UI 重建的 `bg-light.jpg` / `bg-dark.jpg` / `isle-icon.jpg`、双主题 tabBar 图标与 speaker 图标（约 150–350KB/张，均在包内）。
8. **审核前自检**
   - `node scripts/validate-vocab.mjs` 通过；`node --test scripts/test-engine.mjs scripts/test-storage.mjs` 16/16；`npm.cmd run build:mp-weixin` 与 `npm.cmd run build:h5` 均成功；微信开发者工具控制台无报错/无组件样式告警；主题按钮已避让右上角胶囊（`state.md` Wave 14–16）。

## 3. 安全与入库自查（提交前复核）

- [x] `.gitignore` 覆盖：`node_modules/`、`dist/`（含 `dist/dev/`、`dist/build/`）、`unpackage/`、`project.private.config.json`、`.env`、`.env.local`、`*.key`、`.DS_Store`、`.preview/`、`cloudfunctions/*/node_modules/`。
- [x] `git ls-files` 无 `.env*`、`*.key`、`project.private.config.json`、`node_modules`、`dist/`、`unpackage/`、`.DS_Store`、`.preview/`。
- [x] 仓库无 AppSecret、API Key / token、云函数密钥、个人隐私配置（仅 `agent.md` / `state.md` 含「禁止入库」说明文字）。
- [x] 3 张参考原图只在 `docs/ui-references/ref1~3.png`；`src/static` 与 `dist/build/mp-weixin/static` 仅含 `bg-dark.jpg`、`bg-light.jpg`、`isle-icon.jpg`、`tabbar/`、`theme/`，无 `ref*.png`。
- [x] 核心文件完好：`.git`、`src/`、`src/data/vocab.json`、`docs/`、`agent.md`、`spec.md`、`ui-spec.md`、`state.md`、`scripts/validate-vocab.mjs`、`cloudfunctions/syncData`。
- [x] 无「词光 / 高考词汇」界面或业务残留（`state.md` 仅保留历史记录文字）。
- [x] `package-lock.json` 为本地未跟踪文件，未入库未删除。
