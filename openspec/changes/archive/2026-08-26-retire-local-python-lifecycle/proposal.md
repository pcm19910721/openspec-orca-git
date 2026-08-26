## Why

Orca 1.4.188 已原生拥有 Run、Task、Dispatch、Worker、Terminal 与 Worktree 的运行态、重试、release 和恢复语义。Starter 虽已删除 `tools/orca_automation/pipeline.py`，但现行 `tools/supervised_execution/` 仍维护 Run/Task 状态、attempt 预算、恢复决定和审计事件，并暴露独立 dry-run 入口；这会让项目继续保有一套可被扩展为并行生命周期事实源的 Python 模型。

## What Changes

- **BREAKING**：物理删除 `tools/supervised_execution/` 及其命令入口、兼容外观和专用状态机测试。
- 删除现行架构、开发、运行文档和 Starter 复制白名单对该本地生命周期内核的宣传。
- 删除尚未归档、且与 Orca 原生唯一事实源冲突的 `define-supervised-execution-contract` 活跃 change；既有 `openspec/changes/archive/`、`specs/archive/` 历史保持不变。
- 保留 `tools.orca_automation` 的 `check`、`gate`、`integrate`，并以边界测试证明项目 CLI 不创建、等待、重试、释放或清理 Orca 资源。
- 当前操作文档唯一推荐 Orca 原生命令配合项目确定性门禁，且明确 `terminal close` 不能代替 `worker-release`，`release_unknown` 依回执恢复，没有旧 pipeline 回退。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `orca-automation`：把“项目工具仅提供 check/gate/integrate”从接口约束收紧为仓库物理边界，禁止保留另一套 Python Run/Task 状态机、attempt/恢复模型或生命周期入口。

## Impact

- 受影响 workspace：`project-root`。
- 删除旧本地生命周期实现与专用测试；更新边界测试、架构/开发/运行文档和模板复制清单。
- `types/orca_task_contract.schema.json` 仅引用且只读；不修改任何 `types/` 契约。
- 不调用 Orca、不创建或清理 Orca 资源、不提交、不推送、不修改 remote 或 Git 历史。
