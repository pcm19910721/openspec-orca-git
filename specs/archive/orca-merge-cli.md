# Task Spec: Orca 合流权限与 CLI

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：提供 check/execute/merge/cleanup 显式模式和安全合流动作。
- **非目标**：不 push、不 reset、不自动解决冲突。
- **对应 Scenario**：`合流与清理需要显式授权且失败保留现场`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-merge-cli",
  "objective": "提供显式执行合流清理模式和项目 CLI",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-worker-lifecycle"],
  "allowedFiles": ["tools/orca_automation/actions.py", "tools/orca_automation/__main__.py", "tests/test_orca_automation_cli.py"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-m", "unittest", "tests.test_orca_automation_cli", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：先添加权限与命令序列测试并确认入口不存在。
- [x] GREEN：实现合流动作和 CLI。
- [x] REFACTOR：默认 check 且 JSON 输出稳定。
- [x] SCOPE：核对 3 文件、合计 194 行。
- [x] VERIFY：定向 unittest Exit Code 0。

## 验证证据

- RED：CLI 入口不存在，Exit Code 1。
- VERIFY：4 个权限与 CLI 测试通过，Exit Code 0。
