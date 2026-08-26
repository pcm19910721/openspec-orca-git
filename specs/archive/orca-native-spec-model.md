# Task Spec: Orca 原生生命周期规格模型

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：把当前未归档 change 的提案、设计和能力规范从 Python 生命周期调度器改为 Orca 原生资源模型加项目确定性门禁。
- **非目标**：不修改实现、测试、治理入口或共享契约。
- **对应 Scenario**：`Orca 生命周期归属原生资源`、`断点恢复查询原生资源`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-native-spec-model",
  "objective": "将未归档 change 改为 Orca 原生生命周期和项目确定性门禁",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "openspec/changes/add-orca-full-auto-pipeline/proposal.md",
    "openspec/changes/add-orca-full-auto-pipeline/design.md",
    "openspec/changes/add-orca-full-auto-pipeline/specs/orca-automation/spec.md"
  ],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["MODEL", "RECOVERY", "SCOPE", "VERIFY"],
  "validation": [["openspec", "validate", "add-orca-full-auto-pipeline", "--strict", "--no-interactive"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：机器合同中的 3 个 OpenSpec 文件。
- Forbidden：共享契约、实现、测试和所有未列入文件。
- 预算：3 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **MODEL**：明确 Run/Task/Dispatch/Worker/Terminal/Worktree 的身份和运行状态只属于 Orca。
- [x] 2. **RECOVERY**：明确重试、release、outcome_unknown 和断点恢复只查询 Orca 原生资源。
- [x] 3. **SCOPE**：仅修改 3 个白名单文件；实际 diff 164 行。
- [x] 4. **VERIFY**：`openspec validate add-orca-full-auto-pipeline --strict --no-interactive` Exit Code 0。
