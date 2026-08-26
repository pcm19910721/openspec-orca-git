# Task Spec: gate 已提交断点恢复

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让 gate 在干净 worker 中仅对匹配 Task Spec 的 HEAD 任务 commit 重放范围、行数和验证门禁。
- **非目标**：不缓存 gate 结果，不建立运行 ledger，不改变 Orca 生命周期或 integrate/Git 动作。
- **对应 Scenario**：`会话中断后恢复`、`Gate 验证失败`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-gate-committed-recovery",
  "objective": "从匹配 Task Spec 的 Git HEAD commit 重放确定性 gate",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-integrate-git-recovery"],
  "allowedFiles": [
    "specs/active/orca-gate-committed-recovery.md",
    "tools/orca_automation/gate.py",
    "tests/test_orca_automation_gate.py"
  ],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_gate", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec、确定性 gate 与其定向单测。
- Forbidden：共享契约、actions/client、Orca 生命周期、pipeline 及其余文件。
- 预算：3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：干净但匹配的任务 commit 被旧 gate 误报无变化，定向测试 Exit Code 1。
- [x] 2. **GREEN**：用 HEAD subject、commit 文件和 HEAD numstat 重放 gate。
- [x] 3. **REFACTOR**：不缓存证据；任意干净 HEAD、越界或 rename/copy 仍失败。
- [x] 4. **SCOPE**：仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：定向 gate 与真实已提交 worker gate 均为 Exit Code 0。
