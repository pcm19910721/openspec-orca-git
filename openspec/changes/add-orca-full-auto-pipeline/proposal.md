## Why

当前项目外部的 Python pipeline 重复实现了 Orca 已经拥有的 Task/Dispatch 对账、消息等待、重试、release 和资源恢复。真实运行中，首次 `worker-start` 已成功且 Dispatch 已收到 `worker_done`，本地 pipeline 却因错误解析 `message.payload` 再次启动 worker，最终得到 Orca 正确返回的 `task_not_startable`。这证明运行资源状态必须由 Orca 原生模型唯一持有，项目代码只应实施可重复验证的规格、范围、测试与 Git 门禁。

## What Changes

- 将 Orca Run、Task、Dispatch、Worker、Terminal 与 Worktree 的身份、状态、重试、release 和恢复确立为运行态唯一事实源。
- **BREAKING**：整体退役 `tools/orca_automation/pipeline.py` 及其 fake lifecycle 测试；禁止新增本地 attempt 计数、资源映射、递归事件猜测或可反向控制流程的 ledger。
- 项目 CLI 仅保留确定性 `check`、`gate`、`integrate`：分别验证前置合同/基线、精确 Orca worktree 的范围与测试、以及 commit/OpenSpec archive/严格校验/本地安全合流。
- coordinator 在读取当前版本 `orca-cli` 指南后直接调用 Orca 公共命令；断点恢复仅查询 Orca Run/Task/Dispatch/Worker/Worktree，再决定 retry-of、stop/abandon、worker-release 或精确 worktree 清理。
- 成功链路固定为规格与 Task Spec、Orca 原生派发、worker_done、项目 gate、commit 与 OpenSpec archive/validate、master 本地合流、worker-release、`orca worktree rm` 完整精确 ID。
- 失败链路不得修改 master、归档 change 或删除 worktree，并保留 Orca 资源供新会话仅凭原生状态恢复。

## Capabilities

### New Capabilities

- `orca-automation`：定义 Orca 原生生命周期与项目确定性门禁之间的边界、成功链路和失败恢复语义。

### Modified Capabilities

- `project-governance`：要求 coordinator 直接使用 Orca 原生资源，不再使用 Python pipeline 管理生命周期。

## Impact

- 受影响 workspace：`project-root`。
- 保留 `types/orca_task_contract.schema.json`、合同解析、前置检查、独立 gate 与安全 Git/OpenSpec 合流价值。
- 退役 Python 生命周期模块、相应 fake lifecycle 测试和旧统一入口文档；更新根规则、控制清单与 operations 指南。
- 不安装依赖、不 push、不 reset、不修改 remote、不自动解决冲突；所有运行资源操作使用 Orca 返回的完整精确 ID。
