# Task Spec: Orca 原生生命周期操作指南

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：将 operations 文档改为 coordinator 直接调用 Orca 公共命令并调用项目确定性门禁。
- **非目标**：不修改根规则、实现、测试或共享契约。
- **对应 Scenario**：`完整成功闭环`、`Outcome unknown`、`Release 尚未结算`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-native-operations-docs",
  "objective": "记录 Orca 原生命令协调和项目确定性门禁操作顺序",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-native-governance-docs"],
  "allowedFiles": ["docs/operations/README.md", "docs/operations/orca-lifecycle.md", "docs/operations/orca-automation.md"],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "AGENTS.md", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "RECOVERY", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-c", "from pathlib import Path; ps=list(Path('docs/operations').glob('orca-*.md'))+[Path('docs/operations/README.md')]; s='\\n'.join(p.read_text(encoding='utf-8') for p in ps); assert '--execute' not in s and '--merge --cleanup' not in s and 'retry-of' in s and 'release_pending' in s and 'outcome_unknown' in s"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：机器合同中的 3 个 operations 文件。
- Forbidden：根规则、实现、测试、契约和所有未列入文件。
- 预算：3 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：旧文档仍指向 Python lifecycle，目标检查 Exit Code 1。
- [x] 2. **GREEN**：记录版本指南、原生 Run/Task/Dispatch/Worker/Worktree 和 `check/gate/integrate` 顺序。
- [x] 3. **RECOVERY**：记录 retry-of、outcome_unknown、release_pending/release_unknown 与失败保留。
- [x] 4. **SCOPE**：仅修改 3 个白名单文件；实际 diff 131 行。
- [x] 5. **VERIFY**：Task Spec 验证命令与 OpenSpec strict validate Exit Code 0。
