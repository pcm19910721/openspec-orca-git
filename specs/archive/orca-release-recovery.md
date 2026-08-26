# Task Spec: Orca worker release 有界恢复

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：worker 成功后若首次 release 因终端关闭竞态失败，coordinator 安全重放一次幂等 release，再继续独立 gate 与合流。
- **非目标**：不无限重试、不关闭不属于该 Dispatch 的终端、不删除失败现场。
- **对应 OpenSpec Scenario**：`全自动执行遵循确定性的 Orca 生命周期`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-release-recovery",
  "objective": "为 worker-release 的终端关闭竞态提供一次幂等重放恢复",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_pipeline", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`tools/orca_automation/pipeline.py`、`tests/test_orca_automation_pipeline.py`
- Forbidden：契约、Git 动作模块及所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [x] 1. **RED**：复现首次 release 失败会中断成功 worker 的问题。
- [x] 2. **GREEN**：仅对同一 Dispatch 有界重放一次幂等 release。
- [x] 3. **REFACTOR**：成功与失败 worker 共用释放助手，不改变其他生命周期顺序。
- [x] 4. **SCOPE**：核对仅 2 个白名单实现/测试文件且不超过 300 行。
- [x] 5. **VERIFY**：定向测试与全量回归均 Exit Code 0。

## 验证证据

- RED：新增竞态测试在旧实现中抛出 `CommandError: release race`，Exit Code 1。
- GREEN：pipeline 定向测试 3/3 通过，Exit Code 0。
- SCOPE：2 个实现/测试文件，41 行新增、2 行删除；Task Spec 为协调记录。
- VERIFY：全量 83 项测试、OpenSpec 4/4 严格校验、项目检查均 Exit Code 0。
