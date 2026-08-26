# Task Spec: Orca 原生生命周期治理文档

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让根规则、控制清单和根 README 只指向 Orca 原生生命周期与确定性项目门禁。
- **非目标**：不修改 operations、实现、测试或共享契约。
- **对应 Scenario**：`Orca 使用原生监督生命周期`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-native-governance-docs",
  "objective": "迁移根规则控制清单和 README 到 Orca 原生生命周期",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["AGENTS.md", "control/projects.json", "README.md"],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "docs/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-c", "from pathlib import Path; ps=[Path('AGENTS.md'),Path('README.md'),Path('control/projects.json')]; s='\\n'.join(p.read_text(encoding='utf-8') for p in ps); assert '--execute' not in s and '--merge --cleanup' not in s and 'worker-release' in s and 'check' in s and 'gate' in s and 'integrate' in s"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：机器合同中的 3 个治理入口文件。
- Forbidden：operations、实现、测试、契约和所有未列入文件。
- 预算：3 文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：旧 `--execute`/`--merge --cleanup` 生命周期入口使目标检查 Exit Code 1。
- [x] 2. **GREEN**：根规则与 README 改为原生资源 + `check/gate/integrate`，控制清单重命名确定性验证。
- [x] 3. **SCOPE**：仅修改 3 个白名单文件；实际 diff 29 行。
- [x] 4. **VERIFY**：Task Spec 验证命令 Exit Code 0。
