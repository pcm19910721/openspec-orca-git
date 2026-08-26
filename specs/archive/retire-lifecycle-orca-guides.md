# Task Spec: 明确 Orca 指南无旧 pipeline 回退

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：在两份现行 Orca 指南中明确项目不提供旧 pipeline 回退。
- **非目标**：不修改命令语义、Orca 本体、实现、历史 archive 或共享契约。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-orca-guides","objective":"明确 Orca 指南不存在旧 pipeline 回退","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":["retire-lifecycle-usage-docs"],"allowedFiles":["specs/active/retire-lifecycle-orca-guides.md","docs/operations/orca-automation.md","docs/operations/orca-lifecycle.md"],"forbiddenFiles":["types/**","tools/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["AUDIT","UPDATE","SCOPE","VERIFY"],"validation":[["python","-c","from pathlib import Path; s='\\n'.join(Path(p).read_text(encoding='utf-8') for p in ['docs/operations/orca-automation.md','docs/operations/orca-lifecycle.md']); assert '不提供旧 pipeline 回退' in s and 'terminal close' in s and 'release_unknown' in s"]]}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec 与两份现行 Orca 操作指南。
- Forbidden：实现、契约、历史 archive 及所有未列入文件。
- 预算：3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **AUDIT**：确认两份指南现有命令仍以 Orca 原生资源为事实源。
- [x] 2. **UPDATE**：明确没有旧 pipeline/dry-run 回退。
- [x] 3. **SCOPE**：仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 4. **VERIFY**：文档边界检查 Exit Code 0。
