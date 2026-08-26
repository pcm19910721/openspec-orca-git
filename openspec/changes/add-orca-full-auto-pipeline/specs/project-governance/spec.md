## MODIFIED Requirements

### Requirement: Orca 使用完整监督生命周期
系统 MUST 提供基于已安装 Orca CLI 公共接口的自动执行入口。coordinator MUST 从已校验的 OpenSpec 与机器可读 Task Spec 创建 Run 和有界 Task、在隔离 worktree 启动受监督 worker、监听 question、escalation 与 worker_done，并在 worker_done 后独立检查 Scope Lock、修改规模和验证命令退出码；只有门禁通过且操作者显式授权时才可提交、合流或清理。系统 MUST NOT 因读取规则或清单自行启动代理，不得把 worker 自报成功等同于验收，不得自动 reset 或推送远端。

#### Scenario: Worker 请求决定
- **WHEN** worker 对任务边界内的真实选择发送 question
- **THEN** coordinator 依据规格回答并保留在同一 Run 的监督链路中

#### Scenario: Worker 完成并验收
- **WHEN** worker_done 包含修改和验证摘要
- **THEN** coordinator 在目标 worktree 独立核对实际差异并执行 Task Spec 验证命令，只有全部 Exit Code 0 且范围合法时才报告通过

#### Scenario: 自动合流未获授权
- **WHEN** 任务已通过独立验收但操作者没有提供提交合流授权
- **THEN** 系统保留可检查 worktree 并停止在合流之前
