# Task Spec: Orca 原生生命周期治理增量

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：更新治理增量和 change 清单，记录旧 Python 生命周期整体退役及剩余实施验收。
- **非目标**：不修改实现、文档或共享契约。
- **对应 Scenario**：`Worker 完成后独立门禁`、`失败保留可恢复资源`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-native-spec-governance",
  "objective": "更新治理增量和剩余任务以整体退役 Python 生命周期",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-native-spec-model"],
  "allowedFiles": [
    "openspec/changes/add-orca-full-auto-pipeline/tasks.md",
    "openspec/changes/add-orca-full-auto-pipeline/specs/project-governance/spec.md"
  ],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["GOVERNANCE", "TASKS", "SCOPE", "VERIFY"],
  "validation": [["openspec", "validate", "add-orca-full-auto-pipeline", "--strict", "--no-interactive"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：机器合同中的 2 个 OpenSpec 文件。
- Forbidden：共享契约、实现、测试和所有未列入文件。
- 预算：2 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **GOVERNANCE**：治理规范要求 coordinator 直接调用 Orca 公共命令，项目工具不持有生命周期。
- [x] 2. **TASKS**：把 5.x 改为规格迁移、工具退役、原生命令指南和真实双链路验收。
- [x] 3. **SCOPE**：仅修改 2 个白名单文件；实际 diff 33 行。
- [x] 4. **VERIFY**：change strict validate 与全量 strict validate 均 Exit Code 0。
