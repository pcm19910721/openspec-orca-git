## Why

当前 Starter Repository 缺少一套可直接用于日常子任务的轻量规格目录、强类型契约示例和量化执行边界。需要在保留 OpenSpec 为规范事实源的同时，为单任务开发提供简洁、可复制且以自动化退出码验收的 Spec/TDD 底座。

## What Changes

- 在项目根新增 `specs/templates/`、`specs/active/`、`specs/archive/` 与 `types/`。
- 重写根 `AGENTS.md`，建立契约先行、3-5-300 拆分、Scope Lock、TDD Exit Code 0 验收和三轮硬止损规则。
- 新增标准子任务模板，固定任务目标、契约引用、文件白名单/黑名单、3~5 项 Checklist 和自动化验证命令。
- 新增 TypeScript API 强类型契约示例。
- 将失败止损限定为安全回滚：不得重置共享工作区或无关修改；只有隔离任务、明确检查点与操作者授权同时存在时才允许执行 Git reset。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `project-governance`：增加轻量 Spec/TDD 目录与模板要求，并把根 AGENTS 的任务执行约束调整为契约先行、量化拆分、Scope Lock、自动化验收和安全止损。

## Impact

- 受影响 workspace：`project-root`。
- 修改 `AGENTS.md`。
- 新增 `specs/templates/task_spec.template.md`、`specs/active/.gitkeep`、`specs/archive/.gitkeep` 和 `types/api_contract.ts`。
- 新增本 change 的 OpenSpec 规划制品；不删除现有实现、不安装依赖、不执行 Git reset、不提交或推送。
