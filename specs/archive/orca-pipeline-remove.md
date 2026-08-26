# Task Spec: 删除 Python Orca 生命周期实现

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：删除已禁用并缩小的 pipeline.py 与残余 fake lifecycle 测试文件。
- **非目标**：不删除 contract/gate/preflight 或其他项目门禁价值。
- **对应 Scenario**：`新会话断点恢复`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-pipeline-remove",
  "objective": "彻底删除 Python Orca 生命周期实现及残余 fake 测试",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-fake-lifecycle-prune"],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/contract.py", "tools/orca_automation/gate.py", "tools/orca_automation/preflight.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["REMOVE", "IMPORT", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-c", "from pathlib import Path; assert not Path('tools/orca_automation/pipeline.py').exists() and not Path('tests/test_orca_automation_pipeline.py').exists(); import tools.orca_automation.__main__"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] 1. **REMOVE**：删除 pipeline 和残余 fake lifecycle 测试。
- [x] 2. **IMPORT**：项目 CLI 不再导入或依赖 pipeline。
- [x] 3. **SCOPE**：只删除 2 个白名单文件；本步删除 236 行。
- [x] 4. **VERIFY**：文件不存在与 CLI import 验证 Exit Code 0。
