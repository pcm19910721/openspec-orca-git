# Task Spec: Orca 独立验收门禁

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：独立检查 worker worktree 的路径、规模和验证命令。
- **非目标**：不启动 worker、不提交或合流。
- **对应 Scenario**：`独立门禁约束范围和验证`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-independent-gate",
  "objective": "独立检查 worker worktree 的 Scope Lock 规模和验证命令",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-preflight"],
  "allowedFiles": ["tools/orca_automation/gate.py", "tests/test_orca_automation_gate.py"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-m", "unittest", "tests.test_orca_automation_gate", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：先添加范围与退出码测试并确认模块不存在。
- [x] GREEN：实现 Git 差异与验证命令门禁。
- [x] REFACTOR：统一结构化门禁结果。
- [x] SCOPE：核对 2 文件、合计 177 行。
- [x] VERIFY：定向 unittest Exit Code 0。

## 验证证据

- RED：门禁模块不存在，Exit Code 1。
- VERIFY：4 个测试全部通过，Exit Code 0。
