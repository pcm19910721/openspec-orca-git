# AGENTS.md

## 作用域与唯一事实源

本文件是项目根及全部子目录的唯一协作宪法。任务目标以用户当前指令为准；可观察行为以 `openspec/specs/` 和适用的 `openspec/changes/` 为规范事实源；当前子任务的执行边界以 `specs/active/` 下的 Task Spec 为准；共享数据结构以 `types/` 下的强类型契约为准。

事实发生冲突且不能解释为活跃变更增量时，立即停止猜测并请求明确决定。

## 需求讨论与实施门禁

- 用户描述问题、体验、想法、方案或取舍时，默认处于讨论阶段；试探性表达和技术关键词本身不构成需求正式化或实施授权。
- 讨论阶段允许只读分析、资料核对、复述和澄清，但不得创建或修改 OpenSpec change，也不得创建 Task Spec、Orca 资源、Worktree 或实现修改。
- 候选需求已经基本清楚时，代理必须先用适合用户理解的日常语言提供通俗确认单，至少说明：
  - **遇到的问题**；
  - **希望得到的结果**；
  - **范围内事项**与**范围外事项**；
  - **验收方式**，优先描述用户能够直接操作或观察的行为；
  - **未决事项**。
- 会改变范围、用户可见结果或验收标准的未决事项必须继续讨论，不得由代理自行决定。
- **需求正式化确认**：只有用户在看过通俗确认单后明确要求正式化，才允许创建或更新 OpenSpec；该确认只授权创建或更新 OpenSpec，不等于实施授权。
- OpenSpec 完成并通过严格校验后，代理必须再次用通俗语言说明会实现什么、不实现什么以及如何验收，并等待用户审阅。
- **实施确认**：只有用户确认对应 OpenSpec 准确并明确要求开始实施后，才允许创建实现 Task Spec、启动 Orca/Worktree 或修改实现。
- 用户在 OpenSpec 审阅时改变目标、边界或验收标准，必须先更新 OpenSpec、重新提供通俗说明并重新取得实施确认；OpenSpec 尚不存在时收到的直接实施表达不能跳过审阅门。

## 任务启动协议

开始修改前必须依次完成：

1. 读取本文件、相关 OpenSpec spec/change 和 `specs/active/` 中的当前 Task Spec。
2. 读取 Task Spec 引用的全部 `types/` 契约，并确认契约在本子任务中只读。
3. 检查工作区现有修改，区分用户/他人内容与本任务内容。
4. 确认 Scope Lock 的允许文件、禁止文件和验证命令。
5. 确认 Checklist 只有 3~5 项，预计修改不超过 300 行且不超过 3 个文件。
6. 行为新增或缺陷修复先运行目标测试并取得预期失败，再开始实现。

缺少活跃 Task Spec、契约引用、文件白名单或自动化验证命令时，不得开始编码。

## 契约先行

- 开发前必须先在 `types/` 下建立或确认强类型契约。
- 普通实现子任务不得修改已引用契约；`types/` 在该子任务中视为只读。
- 如果契约需要变化，必须停止当前任务，建立独立的契约变更 Task Spec，先更新契约及其验证，再派生实现任务。
- 实现、测试和文档不得私自扩展、猜测或复制一套与契约不一致的数据结构。

## 3-5-300 量化拆分

- 一个 Task Spec 的 Checklist 必须只有 3~5 项。
- 单个子任务的实际 diff（新增与删除合计）不得超过 300 行。
- 单个子任务最多修改 3 个文件；新建文件也计入。
- 预计或实际超限时必须停止并拆分新的 Task Spec，不得以“顺手修改”为由扩大任务。

## Scope Lock（范围锁）

- 只允许修改 Task Spec `Allowed Files` 中逐项列出的文件。
- `Forbidden Files`、未列入白名单的文件、父目录和相邻模块一律禁止修改。
- 移动、删除、重命名和生成文件都属于修改操作，必须被显式授权。
- 发现必须越界才能完成目标时，停止当前任务并修订规格；不得先修改后补授权。
- 始终保留用户和其他协作者的现有修改，不撤销、不覆盖、不格式化无关内容。

## TDD 验证闭环

行为新增和缺陷修复必须遵循：

1. **RED**：运行与目标 Scenario 对应的自动化测试，记录预期的非零退出码和失败摘要。
2. **GREEN**：完成最小实现，运行同一测试并取得 Exit Code 0。
3. **REFACTOR**：整理实现后重复相关测试，仍须 Exit Code 0。
4. **VERIFY**：执行 Task Spec 列出的全部验证命令；所有命令均须 Exit Code 0。

Exit Code 0 是任务完成的唯一验收标准。口头说明、“看起来正常”、日志摘要、部分测试通过或人工声称通过都不能替代自动化退出码证据。

## 三轮硬止损

- 同一失败连续两轮出现时，停止盲目微调，核对 Spec、契约、Scope Lock 和失败证据。
- 第三轮仍出现同一失败时，立即停止当前 Session，保留失败命令、退出码和最小复现，开启干净 Session 从 Spec 与失败测试重新分析。
- 不得对共享或脏工作区执行无目标 `git reset`。
- 只有同时满足以下条件时，才允许在操作者明确授权后执行任务级 Git reset：任务位于隔离分支或 worktree；存在明确的任务前检查点；已核对 reset 不会触碰用户或他人的修改；reset 目标已精确指定。
- 不满足安全条件时只停止并报告，不自动清理、回滚或删除文件。

## OpenSpec 与完成检查

- 新需求或可观察行为变化必须先创建或更新 OpenSpec change，并在实施前通过严格校验。
- 实现时逐项维护 `specs/active/` Task Spec 的 Checklist；完成并合流后移入 `specs/archive/`。
- 报告完成前必须确认：契约未被越权修改、实际文件和 diff 规模未越界、Checklist 已完成、全部自动化验证 Exit Code 0、相关 OpenSpec 严格校验通过。
- 不得擅自提交、推送、创建 remote、安装可选依赖或修改 Git 历史。

## Orca 原生生命周期

- 每次 Orca 操作前必须运行 `orca skills get orca-cli` 读取当前二进制的版本匹配指南；涉及 Run、Task、Dispatch 或受监督 Worker 时再读取 `orca skills get orchestration`，不得凭记忆猜命令。
- Orca 是 Run、Task、Dispatch、Worker、Terminal、Worktree 的身份、状态、重试、release 和资源恢复唯一事实源。coordinator 直接调用 Orca 公共命令，并始终复制回执中的完整精确 ID。
- 项目 CLI 只提供确定性 `check`、`gate`、`integrate`：合同/OpenSpec/Git 基线检查、精确 worker worktree 的 Scope Lock/3-5-300/测试门禁，以及 commit/OpenSpec archive/严格校验/本地安全合流。
- 项目代码不得等待或轮询 Orca 消息、维护 attempt 计数、保存 Dispatch/Terminal 映射、递归猜测事件结构，或持久化可反向控制流程的本地 ledger；本地记录只能是只读审计证据。
- `worker_done` 仅允许进入项目 `gate`。全部验证 Exit Code 0 后才可 `integrate`；成功合流后执行 `worker-release`，最后用完整 worktree ID 调用 `orca worktree rm`。
- 失败时不得修改 master、归档 OpenSpec 或删除 worktree。重试使用 Orca `retry-of`；`outcome_unknown`、`release_pending` 和 `release_unknown` 按 Orca 原生回执恢复，`terminal close` 不得替代 `worker-release`。
- Orca question 或 escalation 必须暂停并取得真实决定；不得由项目执行器猜测答案。禁止自动 push、reset、remote 变更或冲突解决。
