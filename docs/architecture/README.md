# 架构

本项目骨架由四个职责面组成，全部以根目录文件为唯一真源：

1. **事实面**：`openspec/` 保存正式规格、活跃变更和归档历史。
2. **控制面**：`control/projects.json` 描述当前逻辑项目、workspace、角色、文档入口和验证命令。
3. **执行面**：`tools/` 负责安全初始化、把根规范文件应用到已有项目，以及验证结构和映射。
4. **协作面**：根 `AGENTS.md` 路由代理任务，Orca 管理 Run/Task、定向派发和消息生命周期。

根目录本身就是 Starter Repository，不存在第二套生成项目结构。应用工具通过显式白名单读取根 `AGENTS.md`、通用 docs、OpenSpec 基线和当前控制清单；只有项目身份字段会参数化。

项目清单使用 JSON，因为 Python 标准库即可准确解析。验证命令使用参数数组，只供审计和显式执行；读取清单不会自动运行命令或启动代理。

## 受监督执行合同内核

已实现的受监督执行边界位于 [`tools/supervised_execution/`](../../tools/supervised_execution/)。它不是调度器或 orchestrator，依赖方向固定为：不可变领域值 → 细粒度纯动作 → `ports.py` 端口 → `adapters/` 只读适配器 → 可选组合入口。完整动作表见[受监督执行动作边界](supervised-execution-actions.md)。

- `contract_validation.py`、`revision_validation.py` 和 `dependency_validation.py` 分别处理单合同、修订关系和任务集合，不读取 workspace。
- `path_policy.py`、`scope_analysis.py`、`scope_authorization.py` 和 `scope_expansion.py` 分别处理路径、冲突、单次操作和扩围；文件系统链接解析由 `adapters/filesystem.py` 实现。
- `verification.py`、`failure_fingerprint.py`、`budget_policy.py` 与 `hard_stop_policy.py` 只返回证据或停止决策；`PAUSED`、`ESCALATED` 和 `retry_allowed=False` 是未来执行器必须兑现的指令，不等于外部状态已经改变。
- `recovery_policy.py`、`transition_policy.py` 和 `audit_log.py` 分别处理恢复、原子状态转换和纯追加；worker 不能获得 `DONE` 目标状态，生成 Audit Event 不等于事件已经持久化。
- `ports.py` 隔离 workspace、最终路径、基线、证据和审计存储；核心不依赖 Git、Orca、异步框架或进程执行。
- `adapters/manifest.py` 只读并固化 `control/projects.json` 的 workspace 与验证条目，绝不执行其中的 `validation.command`。
- `models.py`、`validation.py`、`scope_lock.py`、`stop_policy.py` 和 `state_machine.py` 只保留兼容转发，新实现不得依赖这些聚合外观。

当前没有 Task/证据/审计持久化、worktree 管理、命令执行、并发调度、自动冲突解决或自动合并适配器。
