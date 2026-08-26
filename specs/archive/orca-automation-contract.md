# Task Spec: Orca 自动化机器合同

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：建立可解析、可校验的单文件 Task Spec 合同。
- **非目标**：不启动 Orca、不执行 worker、不修改 Git。
- **对应 Scenario**：`orca-automation / Task Spec 可被机器校验`

## 契约引用

- `types/orca_task_contract.schema.json`：本任务创建的强类型合同。
- 契约状态：**独立契约变更任务，可写**。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "contract-change",
  "taskId": "orca-automation-contract",
  "objective": "建立可解析、可校验的单文件 Task Spec 合同",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "types/orca_task_contract.schema.json",
    "tools/orca_automation/contract.py"
  ],
  "forbiddenFiles": ["tools/supervised_execution/**"],
  "checklist": ["RED", "CONTRACT", "GREEN", "SCOPE", "VERIFY"],
  "validation": [
    ["python", "-c", "from tools.orca_automation.contract import load_task_spec; t=load_task_spec('specs/active/orca-automation-contract.md'); assert t.task_id=='orca-automation-contract'"]
  ]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed Files：见机器合同；共 2 个精确文件。
- Forbidden Files：旧执行内核及所有未授权文件。
- 最大 diff：300 行。

## Checklist

- [x] RED：解析器不存在时目标导入命令返回非零。
- [x] CONTRACT：创建 JSON Schema。
- [x] GREEN：实现最小解析与校验。
- [x] SCOPE：核对 2 文件且不超过 300 行。
- [x] VERIFY：目标命令 Exit Code 0。

## 验证证据

- RED：`ModuleNotFoundError`，Exit Code 1。
- VERIFY：合同加载与 `task_id` 断言通过，Exit Code 0。
