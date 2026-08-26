# Task Spec: 从 Starter 复制面删除旧动作文档并保持模板回归

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：从 Starter 复制面删除旧动作文档并保持模板回归。
- **非目标**：不修改 Orca 本体，不调用 Orca，不修改共享契约或白名单外文件。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-template-surface","objective":"从 Starter 复制面删除旧动作文档并保持模板回归","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":["retire-lifecycle-usage-docs"],"allowedFiles":["specs/active/retire-lifecycle-template-surface.md","tools/project_template.py","tests/test_project_template.py"],"forbiddenFiles":["types/**","tools/orca_automation/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["RED","GREEN","SCOPE","VERIFY"],"validation":[["python","-m","unittest","tests.test_project_template","-v"]]}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：仅限合同中逐项列出的精确文件。
- Forbidden：共享契约、保留的 Orca 确定性门禁、历史 archive 及所有未列入文件。
- 预算：最多 3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：目标模板测试先以 Exit Code 1 证明已删除文档仍在复制白名单。
- [x] 2. **GREEN**：从复制白名单移除旧动作文档。
- [x] 3. **SCOPE**：仅修改 3 个白名单文件且实际 diff 不超过 300 行。
- [x] 4. **VERIFY**：模板定向测试 Exit Code 0。
