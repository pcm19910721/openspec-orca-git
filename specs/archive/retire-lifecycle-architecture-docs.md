# Task Spec: 删除本地生命周期动作文档并收口架构说明

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：删除本地生命周期动作文档并收口架构说明。
- **非目标**：不修改 Orca 本体，不调用 Orca，不修改共享契约或白名单外文件。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-architecture-docs","objective":"删除本地生命周期动作文档并收口架构说明","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":["retire-lifecycle-stop-tests"],"allowedFiles":["specs/active/retire-lifecycle-architecture-docs.md","docs/architecture/README.md","docs/architecture/supervised-execution-actions.md"],"forbiddenFiles":["types/**","tools/orca_automation/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["AUDIT","UPDATE","SCOPE","VERIFY"],"validation":[["python","-c","from pathlib import Path; s=Path(\u0027docs/architecture/README.md\u0027).read_text(encoding=\u0027utf-8\u0027); assert \u0027supervised_execution\u0027 not in s and not Path(\u0027docs/architecture/supervised-execution-actions.md\u0027).exists()"]]}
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
