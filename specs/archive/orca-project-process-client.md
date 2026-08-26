# Task Spec: Orca 项目进程客户端收窄

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让 client 只封装无 shell 的普通命令与 Git，不解析或调用 Orca 生命周期。
- **非目标**：不修改 CLI、actions、preflight、pipeline 或共享契约。
- **对应 Scenario**：`Orca 原生资源是运行态唯一事实源`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-project-process-client",
  "objective": "将 client 收窄为普通命令和 Git 的无 shell 进程边界",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/client.py", "tests/test_orca_automation_client.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_client", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`client.py` 与对应测试。
- Forbidden：契约、CLI、actions、pipeline 和所有未列入文件。
- 预算：2 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：ProcessClient 仍暴露 Orca 方法，目标测试 Exit Code 1。
- [x] 2. **GREEN**：删除 Orca JSON envelope、可执行文件选择和生命周期调用。
- [x] 3. **REFACTOR**：保留有界诊断、timeout、argv 与 Git 价值。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件；实际 diff 69 行。
- [x] 5. **VERIFY**：3 项定向测试 Exit Code 0。
