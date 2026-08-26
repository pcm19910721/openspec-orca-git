# Task Spec: 把 foundation change 中旧内核引用明确为已退役历史

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：把 foundation change 中旧内核引用明确为已退役历史。
- **非目标**：不修改 Orca 本体，不调用 Orca，不修改共享契约或白名单外文件。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-foundation-history","objective":"把 foundation change 中旧内核引用明确为已退役历史","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":["retire-lifecycle-change-evidence"],"allowedFiles":["specs/active/retire-lifecycle-foundation-history.md","openspec/changes/initialize-lightweight-spec-tdd-foundation/design.md","openspec/changes/initialize-lightweight-spec-tdd-foundation/tasks.md"],"forbiddenFiles":["types/**","tools/orca_automation/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["AUDIT","UPDATE","SCOPE","VERIFY"],"validation":[["python","-c","from pathlib import Path; s=\u0027\\n\u0027.join(Path(p).read_text(encoding=\u0027utf-8\u0027) for p in [\u0027openspec/changes/initialize-lightweight-spec-tdd-foundation/design.md\u0027,\u0027openspec/changes/initialize-lightweight-spec-tdd-foundation/tasks.md\u0027]); assert \u0027已退役历史\u0027 in s"]]}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：仅限合同中逐项列出的精确文件。
- Forbidden：共享契约、保留的 Orca 确定性门禁、历史 archive 及所有未列入文件。
- 预算：最多 3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **AUDIT**：完成本批的有界动作。
- [x] 2. **UPDATE**：完成本批的有界动作。
- [x] 3. **SCOPE**：完成本批的有界动作。
- [x] 4. **VERIFY**：完成本批的自动化验证并取得 Exit Code 0。
