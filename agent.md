# agent.md — 总控开发 Agent 工作规则

> 本文件定义本项目的开发流程与纪律。任何一次行动（写代码、改配置、建 worktree、提交）之前，必须先读 `spec.md`、`ui-spec.md`、`state.md`。

## 1. 角色与分工

- **总控 Agent**：维护 `main` 分支、`spec.md / ui-spec.md / state.md`、Wave 调度、合并、发布与最终验收。
- **模块 Agent / worktree**：在 `D:\english-vocab-wt\<branch>` 独立工作区并行开发，只改本分支契约范围内的文件。
- 团队名义 5 人，实际由用户一人主导；Agent 负责拆分、执行、回写与记录，关键决策先给方案再执行。

## 2. 每次行动前的固定流程

1. 读 `spec.md`、`ui-spec.md`、`state.md`（含冻结的数据契约）。
2. 确认本次改动落在 `state.md` 的哪个模块 / 分支、是否触碰冻结契约。
3. 执行改动；发现契约需变更时，先提方案，不得私自改冻结字段。
4. 回写 `state.md`：更新进度、worktree 状态、commit 索引、下一步。
5. 给出清晰的 git commit 信息（conventional commits 格式），在对应分支提交。

## 3. 硬性红线

- **不堆功能**：只把「今日新词 → 复习旧词 → 结算反馈」词汇核心闭环做扎实；统计、记录明细为闭环配套，不引入社区、排行榜、打卡组、支付等旁路功能。
- **不提交敏感文件**：`project.private.config.json`、`AppSecret`、`.env`、`.env.local`、`*.key`、`cloudfunctions/*/node_modules/` 一律不入库；`.gitignore` 必须覆盖。
- **不混淆双套源码**：迁移完成后删除原生 `miniprogram/` 模板页面，微信开发者工具只指向 uni-app 编译输出 `dist/dev/mp-weixin` 或 `dist/build/mp-weixin`。
- **本地优先**：本地存储必须独立可靠；云同步为可选开关 + 预留接口，失败静默降级，绝不阻塞核心闭环。

## 4. 提交与分支规范

- Commit 格式：`<type>(<scope>): <中文简述>`，type 取 `docs / feat / fix / chore / refactor / test / build`。
- 分支按 Wave 从 `main` 拉出，每个 worktree 独立目录、独立验收、`git merge --no-ff` 合回 `main`，保留分叉与合并历史。
- 每完成一步必须回写 `state.md` 并给出 commit 信息；不主动 `git push`（需用户确认）。

## 5. 不确定时的处理

遇到架构、契约、托管方式等不确定项：先列方案与权衡 → 等用户确认 → 再执行。不擅自猜测、不留半成品。

## 6. 验收清单（收尾逐条核对）

- [ ] 双入口：微信小程序体验版 + 公开 H5 网址（均可手机访问）
- [ ] 真实学习记录：明细 + 统计页，含时间/学习内容/结果/耗时，可按天回看
- [ ] 独立 JSON 词库 300+ 条，含 word / phonetic / meaning / example / exampleZh / level
- [ ] 学习闭环：今日新词 → 复习旧词 → 结算反馈
- [ ] 间隔重复 1/2/4/7/15 天，答错次日重现
- [ ] 本地持久化独立可靠，云同步可选降级
- [ ] 加分项：3 种学习方法调研、使用痕迹、近 7 天柱状图 + 热力图、3 个 UI 参考、4 份过程文档、GitHub 清晰提交、多 agent + git worktree 记录
