# Task Spec: 禁用 Python Orca 生命周期 pipeline

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：永久禁用 pipeline 执行入口，使其不能创建、等待、重试或释放 Orca 资源。
- **非目标**：本步不一次删除全部旧文件，不修改 CLI/client/gate/契约。
- **对应 Scenario**：`Orca 原生资源是运行态唯一事实源`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-pipeline-disable",
  "objective": "永久禁用 Python Orca 生命周期 pipeline 执行入口",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-project-cli"],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/__main__.py", "tools/orca_automation/client.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "DISABLE", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_pipeline.PipelineTests.test_pipeline_is_retired", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：pipeline 与其旧测试文件。
- Forbidden：契约、CLI、client 和所有未列入文件。
- 预算：2 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：旧 execute_tasks 继续读取 Task/执行生命周期，目标测试 Exit Code 1。
- [x] 2. **DISABLE**：入口只返回明确退役错误，不执行任何 Orca 命令。
- [x] 3. **SCOPE**：仅修改 2 个白名单文件；本步 diff 290 行。
- [x] 4. **VERIFY**：退役定向测试 Exit Code 0。
