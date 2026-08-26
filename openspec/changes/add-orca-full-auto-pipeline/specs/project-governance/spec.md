## MODIFIED Requirements

### Requirement: Orca 使用原生监督生命周期
coordinator MUST 在每次 Orca 操作前读取当前二进制的版本匹配指南，并直接使用 Orca 公共接口管理 Run、Task、Dispatch、Worker、Terminal 和 Worktree。项目工具 MUST 只负责 Task Spec/契约/OpenSpec/Git 基线 check、对精确 worker worktree 的 Scope Lock/3-5-300/测试 gate，以及 commit/OpenSpec archive/严格校验/本地安全合流 integrate；MUST NOT 包装或重复实现 Orca 等待、重试、release、资源映射或断点恢复状态。

#### Scenario: Worker 请求决定
- **WHEN** worker 对任务边界内的真实选择发送 question 或 escalation
- **THEN** coordinator 在 Orca 原生监督链路中取得真实决定，不由项目执行器猜测回答

#### Scenario: Worker 完成并验收
- **WHEN** Orca 原生 Dispatch 收到 worker_done
- **THEN** coordinator 使用完整精确 worktree ID 运行项目 gate，只有范围合法且全部验证 Exit Code 0 才允许 integrate

#### Scenario: 会话中断后恢复
- **WHEN** coordinator 在 Dispatch、release 或清理前后中断
- **THEN** 新会话查询 Orca Run/Task/Dispatch/Worker/Worktree、OpenSpec 和 Git 恢复，不读取本地 lifecycle ledger

#### Scenario: 失败任务保留现场
- **WHEN** worker、gate、归档校验或合流任一步骤失败
- **THEN** master、OpenSpec archive 状态和失败 worktree 保持不变，重试或结算只使用 Orca 原生 retry-of、stop/abandon 与 worker-release 语义
