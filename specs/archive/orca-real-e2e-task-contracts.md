# Task Spec: Orca 原生真实验收任务合同

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：准备一个可完整 integrate 的成功 Task 和一个必然 gate 失败的受控失败 Task。
- **非目标**：本任务不启动 Orca、不创建证据文件、不修改实现或共享契约。
- **对应 Scenario**：`完整成功闭环`、`Gate 验证失败`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-real-e2e-task-contracts",
  "objective": "准备真实成功和受控失败 Orca 验收 Task Spec",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["specs/active/orca-full-auto-smoke.md", "specs/active/orca-controlled-failure-smoke.md"],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["SUCCESS", "FAILURE", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-c", "from tools.orca_automation.contract import load_task_spec; load_task_spec('specs/active/orca-full-auto-smoke.md'); load_task_spec('specs/active/orca-controlled-failure-smoke.md')"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] 1. **SUCCESS**：成功 Task 允许证据、change tasks 和自身 Checklist 三个精确文件。
- [x] 2. **FAILURE**：失败 Task 仅允许一个证据文件且验证标记故意与 worker 输出不同。
- [x] 3. **SCOPE**：仅修改/新增 2 个白名单文件且 diff 小于 100 行。
- [x] 4. **VERIFY**：两份 Task Spec 合同解析 Exit Code 0。
