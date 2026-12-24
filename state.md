# state.md — 进度台账

> 每次行动前必读；每完成一步立即回写本文件并给出 commit 信息。总控 Agent 维护 `main`，模块分支在 `D:\english-vocab-wt\<branch>` 独立 worktree 并行开发。

更新时间：2026-12-24 23:24 (GMT+8)　当前分支：`main`

## 1. 基线

- 仓库：`https://github.com/tang-qx/English-vocab-miniapp.git`，初始提交 `b774c6c chore: init repo`。
- 起点：微信云开发 QuickStart 模板（`miniprogram/` 原生 + `cloudfunctions/`），`appid: wx4cbfcac5315dc680`（公开标识）。
- 已确认架构：uni-app(Vue3+Vite) 单仓；迁移完成后删除旧 `miniprogram/` 模板页面，保留精简 `cloudfunctions/` 作可选云同步。
- 已确认 4 项：H5 优先「发布为应用」+ `base: './'` 兼容静态托管；词库 CET-4/通用高频 300+ 条；云同步先做预留开关、首版不打通。

## 2. 冻结契约状态

| 契约 | 位置 | 状态 |
|---|---|---|
| 数据模型（Word/Progress/Record/Session/Summary） | `spec.md` §4.1-4.6 | 已冻结 v1.0.0 |
| SRS 1/2/4/7/15 + 答错次日重现 | `spec.md` §4.3 | 已冻结 |
| Storage / Engine 接口 | `spec.md` §4.7-4.8 | 已冻结 |
| 页面路由与 TabBar | `spec.md` §4.9 | 已冻结 |
| 编译输出与双入口 | `spec.md` §5 | 已冻结 |
| 设计令牌与组件规范 | `ui-spec.md` | 已冻结 |

## 3. 模块与分支进度

| 模块 | 分支 | worktree | 状态 | 负责人 |
|---|---|---|---|---|
| M0 文档与契约 | `main` | 主仓 | ✅ 已完成 | 总控 |
| M1 脚手架与设计系统 | `feat/scaffold` | `D:\english-vocab-wt\scaffold` | ✅ 已合并 | scaffold-agent |
| M2 词库与算法引擎 | `feat/data-engine` | `D:\english-vocab-wt\data-engine` | ✅ 已合并 | data-engine-agent |
| M3 持久化层 | `feat/storage-sync` | `D:\english-vocab-wt\storage-sync` | ⏳ Wave 2 | 模块 Agent |
| M4 页面与闭环 UI | `feat/pages-ui` | `D:\english-vocab-wt\pages-ui` | ⏳ Wave 2 | 模块 Agent |
| M5 双入口与发布 | `main` | 主仓 | ⏳ 待启动 | 总控 |
| 加分：调研 + UI 参考 | `docs/research` | `D:\english-vocab-wt\docs-research` | ✅ 已合并 | research-agent |

## 4. 执行波次

- **Wave 0（已完成）**：`main` 上建立 `agent.md / spec.md / ui-spec.md / state.md`，冻结全部数据契约。
  - Commit：`5cc2cbc docs: establish agent/spec/ui-spec/state and freeze data contracts`
- **Wave 1（已完成，3 条并行 worktree 均 --no-ff 合并回 main）**：
  1. `docs/research` → `193c516`：3 种学习方法调研（`docs/research/learning-methods.md`）+ 3 个 UI 参考拆解与线框（`docs/ui-references/`）；主闭环取 SRS+语境例句、词根仅润释义。
  2. `feat/data-engine` → `358d967`：`src/data/vocab.json` 331 条 CET-4/通用高频词（cet4 207 / gaokao 50 / core 74）、`engine/srs.js`、`session.js`、`scripts/validate-vocab.mjs`、`scripts/test-engine.mjs`；词库校验通过、6 组单测全通过。
  3. `feat/scaffold` → `226b976`：uni-app(Vue3+Vite) 骨架、`vite.config.js`(`base:'./'`)、`manifest.json`(H5 hash)、6 路由+4 tabBar、`styles/tokens.css` 逐字落地、`.gitignore` 与 `project.config.json` 适配 `dist/dev/mp-weixin`。
  - 合并提交：`35aff87`（research）、`e0589ae`（data-engine）、`90862af`（scaffold）。
- **Wave 2（下一步）**：从 `main` 拉出 `feat/storage-sync` 与 `feat/pages-ui` 两条并行 worktree。
- **Wave 3**：合并回 `main` → M5 双端构建 / 体验版上传 / 公开 H5 发布 / 全量验收。

## 5. Commit 索引

| 分支 | Commit | 内容 |
|---|---|---|
| `main` | `b774c6c` | chore: init repo（基线） |
| `main` | `5cc2cbc` | docs: establish agent/spec/ui-spec/state and freeze data contracts（Wave 0） |
| `docs/research` | `193c516` | docs: add 3 learning-method researches and 3 UI references |
| `main` | `35aff87` | merge: integrate docs/research into main (Wave 1) |
| `feat/data-engine` | `358d967` | feat: add 300+ CET-4 vocab dataset and spaced-repetition engine |
| `main` | `e0589ae` | merge: integrate feat/data-engine into main (Wave 1) |
| `feat/scaffold` | `226b976` | build: scaffold uni-app Vue3+Vite with dual-end config and design tokens |
| `main` | `90862af` | merge: integrate feat/scaffold into main (Wave 1) |

## 6. Worktree 记录

| 分支 | worktree 目录 | 创建 | 合并回 main |
|---|---|---|---|
| `docs/research` | `D:\english-vocab-wt\docs-research` | Wave 1 | `35aff87` |
| `feat/data-engine` | `D:\english-vocab-wt\data-engine` | Wave 1 | `e0589ae` |
| `feat/scaffold` | `D:\english-vocab-wt\scaffold` | Wave 1 | `90862af` |

## 7. 下一步

启动 Wave 2：从 `main` 拉出 `feat/storage-sync`（M3 本地持久化 + 云同步预留开关）与 `feat/pages-ui`（M4 六大页面与学习闭环 UI）两条并行 worktree；完成后回写本文件并给出 commit 信息。

## 8. 风险与备注

- 本地存储按设备隔离：小程序与 H5 数据首版各自独立，云同步预留但默认关闭，不作为验收阻塞项。
- 微信体验版需开发者工具上传并添加体验成员；公开 H5 通过「发布为应用」生成链接，解决非体验成员扫码打不开的问题。
