# Task Spec: integrate Git 断点恢复

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：当任务 commit 已成功但 OpenSpec archive 未启动时，`integrate` 只依据 Git 事实安全续跑。
- **非目标**：不建立本地 lifecycle ledger，不管理 Orca 资源，不放宽 gate 或 merge 门禁。
- **对应 Scenario**：`会话中断后恢复`、`完整成功闭环`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-integrate-git-recovery",
  "objective": "从已匹配 Task Spec 的 Git 任务 commit 恢复 integrate",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-project-integrate-action", "orca-windows-command-resolution"],
  "allowedFiles": [
    "specs/active/orca-integrate-git-recovery.md",
    "tools/orca_automation/actions.py",
    "tests/test_orca_automation_cli.py"
  ],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/client.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_cli", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec、纯 Git/OpenSpec action 和定向 action 测试。
- Forbidden：共享契约、client、Orca 生命周期、pipeline、gate 及其余文件。
- 预算：3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：已存在任务 commit 时，旧实现重复 commit，定向恢复测试 Exit Code 1。
- [x] 2. **GREEN**：仅当 HEAD subject 与变更文件都匹配 Task Spec 时跳过重复 commit。
- [x] 3. **REFACTOR**：恢复只读取 Git，不增加状态文件、attempt 或生命周期语义。
- [x] 4. **SCOPE**：仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：定向 action 测试 Exit Code 0；真实 integrate 由 coordinator 在提交后续跑。
