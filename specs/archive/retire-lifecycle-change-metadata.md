# Task Spec: 删除冲突活跃 change 元数据

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：删除使旧本地状态机 change 保持活跃的隐藏 OpenSpec 元数据。
- **非目标**：不修改 archive、正式 specs、实现或共享契约。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-change-metadata","objective":"删除冲突活跃 change 隐藏元数据","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":["retire-lifecycle-change-evidence"],"allowedFiles":["specs/active/retire-lifecycle-change-metadata.md","openspec/changes/define-supervised-execution-contract/.openspec.yaml"],"forbiddenFiles":["types/**","tools/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["AUDIT","REMOVE","SCOPE","VERIFY"],"validation":[["python","-c","from pathlib import Path; assert not Path('openspec/changes/define-supervised-execution-contract/.openspec.yaml').exists()"]]}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec 与旧活跃 change 的隐藏元数据。
- Forbidden：历史 archive、正式 specs、实现、契约及所有未列入文件。
- 预算：2 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **AUDIT**：完整读取隐藏元数据并确认其只标识冲突 change。
- [x] 2. **REMOVE**：删除隐藏元数据，不归档冲突能力。
- [x] 3. **SCOPE**：仅修改 2 个白名单文件且总 diff 不超过 300 行。
- [x] 4. **VERIFY**：元数据不存在检查 Exit Code 0。
