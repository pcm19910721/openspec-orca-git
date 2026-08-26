# orca-automation Specification

## Purpose
定义 Orca 原生运行生命周期与项目确定性门禁的边界，使任务无需项目外部重复状态机即可执行、验收、合流和恢复。

## Requirements

### Requirement: Task Spec 可被机器校验
系统 MUST 从单个 Task Spec 读取任务标识、目标、OpenSpec change、workspace、worker、契约引用、依赖、Scope Lock、3~5 项 Checklist 和参数数组形式的验证命令；MUST 拒绝缺少字段、路径不精确、允许文件超过 3 个、契约可写、依赖不存在或命令使用 shell 字符串的任务。

#### Scenario: 合法 Task Spec
- **WHEN** Task Spec 包含完整合同、1~3 个精确允许文件、3~5 项 Checklist 和验证 argv
- **THEN** 项目 check 接受任务且不创建或改变任何 Orca 运行资源

#### Scenario: Task Spec 越界
- **WHEN** Task Spec 允许目录、通配符、绝对路径、上级跳转、契约写入或超过 3 个文件
- **THEN** 项目 check 返回可定位诊断和非零退出码

### Requirement: Orca 原生资源是运行态唯一事实源
系统 MUST 让 Orca 独占 Run、Task、Dispatch、Worker、Terminal 与 Worktree 的身份、状态、重试、release 和资源恢复；项目代码 MUST NOT 实现等待循环、attempt 计数、Dispatch/Terminal 映射、递归事件猜测或可反向控制流程的本地 ledger。

#### Scenario: 首次启动已经成功
- **WHEN** worker-start 调用结果不确定但 Orca Task/Dispatch 已显示该启动成功
- **THEN** coordinator 接管精确 Dispatch，且项目工具不得再次启动 worker

#### Scenario: 新会话断点恢复
- **WHEN** coordinator 会话在任务结算前中断
- **THEN** 新会话仅查询 Orca Run/Task/Dispatch/Worker/Worktree、OpenSpec 和 Git 决定下一动作

### Requirement: 项目工具只提供确定性 check gate integrate
项目 CLI MUST 仅提供合同/OpenSpec/Git 基线 check、对精确 Orca worktree 的范围与测试 gate，以及 commit/OpenSpec archive/严格校验/本地安全合流 integrate；这些命令 MUST NOT 创建、等待、重试、释放或删除 Orca 资源。仓库 MUST NOT 保留另一套 Python Run/Task 状态机、attempt 计数、Dispatch/Terminal 映射、递归事件猜测、生命周期 ledger、恢复模型或可执行 pipeline/dry-run 回退入口。

#### Scenario: Worker 自报成功
- **WHEN** Orca 收到 worker_done
- **THEN** coordinator 对该精确 worktree 运行项目 gate，且 worker_done 本身不代表验收通过

#### Scenario: Gate 验证失败
- **WHEN** worktree 越界、超过 3 文件/300 行或任一验证 argv Exit Code 非 0
- **THEN** 项目拒绝 integrate，并保持全部 Orca 资源、Git 现场和 OpenSpec archive 状态不变

#### Scenario: 仓库不存在本地生命周期回退
- **WHEN** 操作者检查项目 Python CLI、现行测试和运行文档
- **THEN** 唯一项目 Orca 子命令为 check、gate、integrate，不存在 pipeline、supervised-execution dry-run、wait/retry/release/cleanup 或 lifecycle ledger 入口

### Requirement: 成功链路按事实源边界完成
系统 MUST 按 OpenSpec/Task Spec、Orca 原生派发、worker_done、项目 gate、commit、OpenSpec archive、全量严格校验、本地 master 合流、worker-release、精确 worktree 清理的顺序完成；所有 Orca 操作 MUST 使用公共回执中的完整精确 ID。

#### Scenario: 完整成功闭环
- **WHEN** worker 修改符合范围且全部自动化验证 Exit Code 0
- **THEN** coordinator 完成 commit、归档、严格校验和本地合流，再正常 release worker 并精确清理已合流 worktree

#### Scenario: 合流存在冲突
- **WHEN** worker commit 与父分支无法干净合流
- **THEN** integrate 在修改父工作区前失败，保持 master 不变且不 release 或清理失败现场

### Requirement: 失败恢复使用 Orca 原生语义
失败尝试 MUST 保持 master、OpenSpec archive 状态和 worktree 不变；重试 MUST 使用 Orca retry-of，outcome_unknown MUST 使用 Orca 原生 stop/abandon 恢复，release_pending 或 release_unknown MUST 依据 Orca 回执继续结算，terminal close MUST NOT 替代 worker-release。

#### Scenario: Outcome unknown
- **WHEN** Dispatch 结果无法确定
- **THEN** coordinator 查询 Orca 原生状态并 stop/abandon 或保留资源，不得依据本地记录重启

#### Scenario: Release 尚未结算
- **WHEN** worker-release 返回 release_pending 或 release_unknown
- **THEN** coordinator 依据同一 Worker/Dispatch 的 Orca 回执恢复，不关闭 terminal 冒充释放
