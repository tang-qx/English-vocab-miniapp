# state.md — 进度台账

> 每次行动前必读；每完成一步立即回写本文件并给出 commit 信息。总控 Agent 维护 `main`，模块分支在 `D:\english-vocab-wt\<branch>` 独立 worktree 并行开发。

更新时间：2026-12-24 23:17 (GMT+8)　当前分支：`main`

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
| M1 脚手架与设计系统 | `feat/scaffold` | `D:\english-vocab-wt\scaffold` | ⏳ 待启动 | 模块 Agent |
| M2 词库与算法引擎 | `feat/data-engine` | `D:\english-vocab-wt\data-engine` | ⏳ 待启动 | 模块 Agent |
| M3 持久化层 | `feat/storage-sync` | `D:\english-vocab-wt\storage-sync` | ⏳ Wave 2 | 模块 Agent |
| M4 页面与闭环 UI | `feat/pages-ui` | `D:\english-vocab-wt\pages-ui` | ⏳ Wave 2 | 模块 Agent |
| M5 双入口与发布 | `main` | 主仓 | ⏳ 待启动 | 总控 |
| 加分：调研 + UI 参考 | `docs/research` | `D:\english-vocab-wt\docs-research` | ⏳ 待启动 | 模块 Agent |

## 4. 执行波次

- **Wave 0（已完成）**：`main` 上建立 `agent.md / spec.md / ui-spec.md / state.md`，冻结全部数据契约。
  - Commit：`docs: establish agent/spec/ui-spec/state and freeze data contracts`
- **Wave 1（下一步）**：从 `main` 拉出 3 条并行 worktree：
  1. `docs/research` → `docs/research/` 3 种学习方法调研 + `docs/ui-references/` 3 个 UI 参考
  2. `feat/data-engine` → `src/data/vocab.json`（300+ 条）+ `engine/srs.js`、`session.js` + 单测 + `scripts/validate-vocab.mjs`
  3. `feat/scaffold` → uni-app(Vue3+Vite) 骨架 + `vite.config.js`(`base:'./'`) + `styles/tokens.css` + 适配 `.gitignore` / `project.config.json` 指向 `dist/dev/mp-weixin`
- **Wave 2**：`main` 合并 Wave 1 后拉出 `feat/storage-sync` 与 `feat/pages-ui`。
- **Wave 3**：合并回 `main` → M5 双端构建 / 体验版上传 / 公开 H5 发布 / 全量验收。

## 5. Commit 索引

| 分支 | Commit | 内容 |
|---|---|---|
| `main` | `b774c6c` | chore: init repo（基线） |
| `main` | `docs: establish agent/spec/ui-spec/state and freeze data contracts` | Wave 0 四份过程文档 + 冻结契约 |

## 6. Worktree 记录

暂无（Wave 1 启动后登记创建/合并时间）。

## 7. 下一步

启动 Wave 1：创建 3 个 git worktree 并分派模块任务；完成后逐分支回写本文件并给出 commit 信息。

## 8. 风险与备注

- 本地存储按设备隔离：小程序与 H5 数据首版各自独立，云同步预留但默认关闭，不作为验收阻塞项。
- 微信体验版需开发者工具上传并添加体验成员；公开 H5 通过「发布为应用」生成链接，解决非体验成员扫码打不开的问题。
