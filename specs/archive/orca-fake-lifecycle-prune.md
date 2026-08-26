# Task Spec: 削减 fake Orca 生命周期测试

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：删除已禁用 pipeline 的大段 fake 生命周期类与行为测试，使最终删除可满足 300 行限制。
- **非目标**：不恢复 pipeline、不修改其他实现或共享契约。
- **对应 Scenario**：`Orca 原生资源是运行态唯一事实源`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-fake-lifecycle-prune",
  "objective": "分批删除已禁用 pipeline 的 fake 生命周期测试",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-pipeline-disable"],
  "allowedFiles": ["tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["PRUNE", "NO-FAKES", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-c", "from pathlib import Path; s=Path('tests/test_orca_automation_pipeline.py').read_text(encoding='utf-8'); assert 'class PipelineTests' not in s and len(s.splitlines()) < 180"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] 1. **PRUNE**：删除 pipeline 行为测试主体和不再使用的 fake 类。
- [x] 2. **NO-FAKES**：文件不再包含 PipelineTests 生命周期测试集合。
- [x] 3. **SCOPE**：只修改 1 个白名单文件；本步删除 194 行。
- [x] 4. **VERIFY**：静态削减验证 Exit Code 0。
