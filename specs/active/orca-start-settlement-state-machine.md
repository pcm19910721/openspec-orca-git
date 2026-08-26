# Task Spec: Orca 启动结算状态机

## 任务目标

- **目标**：`worker-start` 非零时优先采用结构化回执中的精确 Dispatch；缺失时有界等待唯一 Run/Task 候选，并按 worker 状态继续或停止。
- **非目标**：不猜测多个候选、不重复启动、不停止 outcome_unknown worker、不修改 Git 动作。
- **对应 OpenSpec Scenario**：`Worker 启动回执失败但已有副作用`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-start-settlement-state-machine",
  "objective": "用精确回执和有界 Run Task 对账恢复 worker-start 副作用",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/client.py", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_pipeline", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`tools/orca_automation/pipeline.py`、`tests/test_orca_automation_pipeline.py`
- Forbidden：契约、client、Git 动作和所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [ ] 1. **RED**：复现结构化错误回执未被采用以及 Dispatch 延迟可见时旧实现立即失败。
- [ ] 2. **GREEN**：优先采用精确回执；缺失时有界等待唯一新 Dispatch。
- [ ] 3. **REFACTOR**：ready 继续等待、settled 进入结算、unknown/歧义安全停止且不重复启动。
- [ ] 4. **SCOPE**：只修改两个白名单文件且总 diff 不超过 300 行。
- [ ] 5. **VERIFY**：pipeline 定向测试与严格 OpenSpec 校验 Exit Code 0。

## 验证证据

- 待实施。
