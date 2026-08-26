# Task Spec: Orca 安全合流事务

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：worker commit 合流前锁定父 HEAD、执行无工作树冲突预检，合流后验证双父节点和父工作区干净。
- **非目标**：不自动解决冲突、不 reset、不 push、不改变 Orca worktree 清理授权。
- **对应 OpenSpec Scenario**：`合流存在冲突`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-safe-merge-transaction",
  "objective": "在修改父工作区前预检冲突并验证本地非快进合流结果",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/actions.py", "tests/test_orca_automation_cli.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/client.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_cli", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`tools/orca_automation/actions.py`、`tests/test_orca_automation_cli.py`
- Forbidden：契约、pipeline、client 和所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [x] 1. **RED**：复现旧实现未预检冲突、未锁定父 HEAD、未验证 merge commit 的问题。
- [x] 2. **GREEN**：worker commit 后以 `merge-tree --write-tree` 预检，再在父 HEAD 未变化时合流。
- [x] 3. **REFACTOR**：合流后验证第一/第二父节点与干净工作区；冲突时父工作区保持不变。
- [x] 4. **SCOPE**：只修改两个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：真实临时 Git 仓库测试、CLI 定向测试和严格 OpenSpec 校验 Exit Code 0。

## 验证证据

- RED：fake 调用序列缺少冲突预检，真实冲突会把父工作区留在 `UU` 状态；目标测试 Exit Code 1。
- GREEN/REFACTOR：worker commit 后运行 `merge-tree --write-tree`，再次锁定父 HEAD/状态；合流后验证两个父节点与干净工作区。
- VERIFY：CLI 定向测试 6/6（含真实临时 Git 干净/冲突仓库）通过，严格 OpenSpec 校验通过，均 Exit Code 0。
