# Task Spec: Orca 项目确定性 CLI

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：将模块入口改为显式 `check`、`gate`、`integrate` 子命令且不调用 Orca 生命周期。
- **非目标**：不修改 actions、gate、preflight、client、pipeline 或共享契约。
- **对应 Scenario**：`项目工具只提供确定性 check gate integrate`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-project-cli",
  "objective": "提供不调用 Orca 生命周期的 check gate integrate 子命令",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-project-preflight", "orca-project-integrate-action"],
  "allowedFiles": ["tools/orca_automation/__main__.py", "tests/test_orca_automation_cli.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_cli", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：模块入口与对应测试。
- Forbidden：契约、actions、pipeline 和所有未列入文件。
- 预算：2 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：旧入口依赖已移除 cleanup action，导入失败，Exit Code 1。
- [x] 2. **GREEN**：三个子命令分别调用 preflight、gate、integrate action。
- [x] 3. **REFACTOR**：移除 execute/merge/cleanup/max-attempts/wait 参数和 pipeline import。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件；本步 diff 小于 300 行。
- [x] 5. **VERIFY**：5 项定向 CLI/action 测试 Exit Code 0。
