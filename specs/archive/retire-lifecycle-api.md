# Task Spec: 删除 supervised_execution 聚合 API 和 validation 兼容外观

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：删除 supervised_execution 聚合 API 和 validation 兼容外观。
- **非目标**：不修改 Orca 本体，不调用 Orca，不修改共享契约或白名单外文件。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-api","objective":"删除 supervised_execution 聚合 API 和 validation 兼容外观","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":["retire-lifecycle-boundary"],"allowedFiles":["specs/active/retire-lifecycle-api.md","tools/supervised_execution/__init__.py","tools/supervised_execution/validation.py"],"forbiddenFiles":["types/**","tools/orca_automation/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["REMOVE","REFERENCES","SCOPE","VERIFY"],"validation":[["python","-c","from pathlib import Path; assert not Path(\"tools/supervised_execution/__init__.py\").exists() and not Path(\"tools/supervised_execution/validation.py\").exists()"]]}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：仅限合同中逐项列出的精确文件。
- Forbidden：共享契约、保留的 Orca 确定性门禁、历史 archive 及所有未列入文件。
- 预算：最多 3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **REMOVE**：完成本批的有界动作。
- [x] 2. **REFERENCES**：完成本批的有界动作。
- [x] 3. **SCOPE**：完成本批的有界动作。
- [x] 4. **VERIFY**：完成本批的自动化验证并取得 Exit Code 0。
