# Task Spec: project-governance delta 修复

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让当前 OpenSpec change 的 MODIFIED Requirement 标题精确匹配正式规格，使 archive 可应用。
- **非目标**：不改变需求语义，不修改 Python、Orca 生命周期、Git 合流或共享契约。
- **对应 Scenario**：`完整成功闭环`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-project-governance-delta-fix",
  "objective": "修复 project-governance MODIFIED Requirement 标题以支持 OpenSpec archive",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-full-auto-smoke"],
  "allowedFiles": [
    "specs/active/orca-project-governance-delta-fix.md",
    "openspec/changes/add-orca-full-auto-pipeline/specs/project-governance/spec.md"
  ],
  "forbiddenFiles": ["types/**", "tools/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["openspec", "validate", "add-orca-full-auto-pipeline", "--strict", "--no-interactive"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec 与当前 change 的 project-governance delta。
- Forbidden：正式规格、共享契约、Python、Orca 资源及其余文件。
- 预算：2 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：真实 `openspec archive ... --yes` 因 MODIFIED header not found 返回 Exit Code 1，且未改文件。
- [x] 2. **GREEN**：标题精确匹配正式规格中的现有 Requirement。
- [x] 3. **REFACTOR**：保持正文的 Orca 原生生命周期与项目门禁语义不变。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：strict change validate Exit Code 0，由 coordinator gate 后执行 archive。
