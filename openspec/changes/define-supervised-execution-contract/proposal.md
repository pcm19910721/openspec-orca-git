## Why

当前 Starter Repository 已规定 coordinator、Run、有界 Task 和显式验证的基本监督流程，但缺少可机器校验的任务契约、范围锁、验证门禁、状态转换和安全止损规则。若直接实现 worktree、并发调度或自动合并，这些执行组件将各自解释边界和失败语义，容易形成高耦合且不可审计的自动化体系。

## What Changes

- 新增独立的受监督执行契约，统一定义 Task 必填字段、修订规则和完成证据。
- 定义可独立验收、依赖无环且并行写入不冲突的任务切片规则。
- 定义 Scope Lock 的路径、操作和基线约束，以及范围扩展的 coordinator 授权流程。
- 定义面向行为新增、缺陷修复、重构和非代码任务的验证优先/TDD 门禁。
- 定义硬停止、预算停止、升级、恢复和终止语义。
- 定义只返回目标状态、停止指令和审计事件的纯决策动作，供未来执行器、worktree 适配器和调度器消费。
- 明确“拒绝”“暂停”“升级”“追加审计”在本变更中表示领域决策或不可变返回值，不表示外部写入已经冻结、进程已经停止、状态或事件已经持久化。
- 本变更不实现代理启动、命令执行、状态/证据持久化、worktree 管理、并发调度、自动冲突解决或自动合并。

## Capabilities

### New Capabilities

- `supervised-execution`: 定义与具体执行引擎解耦的 Task Contract、任务切片、Scope Lock、验证门禁、安全止损、状态转换决策和审计事件生成；外部强制与持久化不属于本能力。

### Modified Capabilities

无。

## Impact

- 受影响 workspace：`project-root`。
- 新增并细分 `tools/supervised_execution/` 的无副作用合同、策略、端口、只读适配器和 dry-run；更新对应测试、架构/开发/运行文档及 Starter 规范文件白名单。
- `control/projects.json`、正式规格和运行依赖不改变；实现继续只依赖 Python 标准库。
- 未来实现必须以该能力为稳定边界，通过独立适配器连接 `control/projects.json`、Git/worktree 和 Orca，不得让核心契约依赖具体调度或合并实现。
