# Task Spec: Orca 项目 integrate 动作

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：将 actions 收敛为纯 Git/OpenSpec integrate，归档并严格校验后安全本地合流。
- **非目标**：不运行 Orca release/cleanup，不修改 CLI、pipeline、gate 或共享契约。
- **对应 Scenario**：`完整成功闭环`、`合流存在冲突`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-project-integrate-action",
  "objective": "实现 commit OpenSpec archive strict validate 和安全本地 merge 的纯项目动作",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/actions.py", "tests/test_orca_automation_cli.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/__main__.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_cli", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`actions.py` 与 CLI/action 测试。
- Forbidden：契约、CLI 入口、pipeline、Orca cleanup 和所有未列入文件。
- 预算：2 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：integrate action 缺失使定向测试导入失败，Exit Code 1。
- [x] 2. **GREEN**：实现任务 commit、archive commit、validate all 与安全 merge。
- [x] 3. **REFACTOR**：移除 Orca worktree cleanup，保留冲突前置检查和父节点验证。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件；本步 diff 82 行。
- [x] 5. **VERIFY**：4 项定向 action 测试 Exit Code 0。
