# Task Spec: Orca 项目确定性前置检查

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：将 preflight 缩减为 Task Spec/OpenSpec/workspace/Git 基线检查，不读取 Orca runtime。
- **非目标**：不修改 CLI、client、gate、pipeline 或共享契约。
- **对应 Scenario**：`项目工具只提供确定性 check gate integrate`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-project-preflight",
  "objective": "把 preflight 缩减为不读取 Orca runtime 的项目确定性前置检查",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/preflight.py", "tests/test_orca_automation_preflight.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/client.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_preflight", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`preflight.py` 与对应测试。
- Forbidden：契约、CLI、client、pipeline 和所有未列入文件。
- 预算：2 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：无 Orca 方法的 client 触发旧 runtime 查询错误，Exit Code 1。
- [x] 2. **GREEN**：删除 runtime 查询，只保留合同/OpenSpec/workspace/Git 检查。
- [x] 3. **REFACTOR**：报告命名与诊断不再含 pipeline/lifecycle 语义。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件；实际 diff 25 行。
- [x] 5. **VERIFY**：3 项定向测试 Exit Code 0。
