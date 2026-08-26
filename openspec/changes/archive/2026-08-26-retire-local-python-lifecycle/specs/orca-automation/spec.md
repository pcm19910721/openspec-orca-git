## MODIFIED Requirements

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
