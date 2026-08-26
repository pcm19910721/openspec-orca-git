# Task Spec: Orca 全自动真实冒烟

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：由 Orca 在隔离子 worktree 中创建一份可自动验收的真实执行证据，并由 coordinator 完成验证、合流和清理闭环。
- **非目标**：不修改自动化实现、不修改契约、不 push、不 reset、不伪造 Run/Task/Dispatch 标识。
- **对应 OpenSpec Scenario**：`全自动执行遵循确定性的 Orca 生命周期`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-full-auto-smoke",
  "objective": "创建包含 ORCA_FULL_AUTO_SMOKE_OK 标记的真实 Orca 执行证据",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "docs/operations/orca-smoke-evidence.md",
    "openspec/changes/add-orca-full-auto-pipeline/tasks.md",
    "specs/active/orca-full-auto-smoke.md"
  ],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [
    ["py", "-3.14", "-c", "from pathlib import Path; p=Path('docs/operations/orca-smoke-evidence.md'); assert p.is_file() and 'ORCA_FULL_AUTO_SMOKE_OK' in p.read_text(encoding='utf-8')"]
  ]
}
```
<!-- orca-contract:end -->

## Scope Lock（范围锁）

### Allowed Files

- `docs/operations/orca-smoke-evidence.md`

### Forbidden Files

- `types/**`、`tools/**`、`tests/**`
- 所有未列入 Allowed Files 的文件

### 规模预算

- 最大修改文件数：1
- 最大 diff 行数：300（新增与删除合计）

## Checklist

- [x] 1. **RED**：coordinator 确认证据文件尚不存在且验证命令返回非零退出码。
- [x] 2. **GREEN**：worker 仅创建允许的证据文件，写入 `ORCA_FULL_AUTO_SMOKE_OK`。
- [x] 3. **REFACTOR**：保持证据最小、事实化，不写入无法从当前 worktree 验证的运行标识。
- [x] 4. **SCOPE**：独立 gate 确认仅修改 1 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：自动化验证 Exit Code 0，随后由 coordinator 合流并清理 worker。

## Worker 交付要求

创建 `docs/operations/orca-smoke-evidence.md`，包含标题、标记 `ORCA_FULL_AUTO_SMOKE_OK`，以及一句说明该文件由隔离 Orca worker 创建并通过 Task Spec 自动验证。同时把本 Task Spec 的 GREEN/REFACTOR/SCOPE/VERIFY Checklist 勾选，并把 OpenSpec `tasks.md` 的 5.4 勾选。不得修改三个 Allowed Files 以外的文件。完成验证后发送一次 `worker_done`。


## 验证证据

- RED：`py -3.14 -c "...assert p.is_file()..."` 在证据文件不存在时返回 Exit Code 1（`AssertionError`）。
- VERIFY：待真实 Orca 闭环完成后记录。
