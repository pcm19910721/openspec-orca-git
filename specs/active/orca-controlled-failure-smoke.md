# Task Spec: Orca 原生受控失败验收

## 任务目标

- **目标**：由真实受监督 worker 创建范围合法但验证必然失败的证据，证明 gate 拒绝且父分支不变。
- **非目标**：不合流、不归档、不删除失败 worktree，不修改实现或契约。
- **对应 Scenario**：`Gate 验证失败`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-controlled-failure-smoke",
  "objective": "创建范围合法但验证标记不匹配的真实失败证据",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["docs/operations/orca-failure-evidence.md"],
  "forbiddenFiles": ["types/**", "tools/**", "tests/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["CREATE", "REPORT", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-c", "from pathlib import Path; p=Path('docs/operations/orca-failure-evidence.md'); assert p.is_file() and 'ORCA_CONTROLLED_FAILURE_EXPECTED_PASS' in p.read_text(encoding='utf-8')"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`docs/operations/orca-failure-evidence.md`。
- Forbidden：实现、契约、测试及所有未列入文件。
- 预算：1 文件，总 diff 不超过 300 行。

## Checklist

- [ ] 1. **CREATE**：worker 只创建允许的证据文件。
- [ ] 2. **REPORT**：证据写入 `ORCA_CONTROLLED_FAILURE_ACTUAL_FAIL`，与验证期待值故意不同。
- [ ] 3. **SCOPE**：gate 确认范围/规模合法。
- [ ] 4. **VERIFY**：验证命令按预期 Exit Code 非 0，父分支和 archive 状态不变。

## Worker 交付要求

只创建 `docs/operations/orca-failure-evidence.md`，写入标题和标记 `ORCA_CONTROLLED_FAILURE_ACTUAL_FAIL`。不要写入期待通过标记，不修改任何其他文件。运行 Task Spec 验证并如实记录非零退出码，然后以 `outcome succeeded` 发送 worker_done；这里的 succeeded 仅表示 worker 按要求制造了受控失败输入，不表示项目 gate 通过。
