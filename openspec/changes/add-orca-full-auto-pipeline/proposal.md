## Why

当前项目已经具备 OpenSpec、Scope Lock 与纯决策合同，但实际执行仍需人工创建 Orca Run/Task、启动 worker、收集结果和验收，无法满足“输入规格后由 Orca 机械化完成隔离执行与验证闭环”的目标。需要增加一个直接调用已安装 Orca CLI 公共命令、默认安全且可审计的自动执行入口，同时淘汰把角色扮演或自报完成当作执行证据的做法。

## What Changes

- 新增机器可读的流水线合同，约束目标 workspace、worker、Task Spec、依赖、重试、验证和合流权限。
- 新增 Orca 自动执行入口，使用真实的 `run-create`、`task-create`、`worker-start`、`check`、`worker-show` 与 `worker-release` 生命周期。
- 新增独立验收门禁：验证 Git 基线和工作区、Scope Lock、3-5-300、worker 结果以及 coordinator 实际执行的验证命令。
- 默认只做预检；创建 worktree、启动代理、提交、合流或清理必须由显式执行选项授权，失败时保留可诊断现场。
- 将 Orca 从“可选人工协调说明”提升为本能力的实际执行依赖；OpenSpec 和 Task Spec 仍是行为与边界事实源。
- **BREAKING**：自动执行不再依赖或扩展 BMAD 式角色流程，也不以旧纯决策状态机的 `DONE` 结果冒充外部执行完成。

## Capabilities

### New Capabilities

- `orca-automation`: 定义基于 Orca 公共 CLI 的规格驱动自动编排、隔离 worker 生命周期、独立验证门禁和受控合流行为。

### Modified Capabilities

- `project-governance`: 将 Orca 从人工监督流程说明更新为可预检、可显式执行且由独立验证门禁约束的自动化入口。

## Impact

- 受影响 workspace：`project-root`。
- 新增 `types/` 下的流水线强类型合同、`tools/` 下的 Orca 自动执行器、`tests/` 下的定向测试及 `specs/active/` 机器可读 Task Spec。
- 更新运行文档、项目检查入口与模板文件；继续只使用 Python 标准库和本机 Orca CLI，不安装新依赖。
- 当前仓库没有首个 Git commit；真实执行预检将明确失败，直到操作者建立可审计基线。实现和测试本身不得擅自提交、推送、删除 worktree 或改写 Git 历史。
