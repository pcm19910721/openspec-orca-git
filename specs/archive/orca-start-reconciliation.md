# Task Spec: Orca worker-start 副作用对账

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：`worker-start` 返回非零但已经创建 Dispatch 时，按当前 `runId + taskId` 找回唯一的新 Dispatch，并继续等待或验收。
- **非目标**：不猜测多个候选、不跨 Run 接管、不重复启动 worker、不修改契约或 Git 动作。
- **对应 OpenSpec Scenario**：`Worker 自报成功`、`Worker 完成并验收`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-start-reconciliation",
  "objective": "在 worker-start 回执失败后安全找回唯一已创建 Dispatch 并继续生命周期",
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
- Forbidden：契约、客户端、Git 动作和所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [x] 1. **RED**：复现 `worker-start` 产生唯一 succeeded Dispatch 后返回非零，旧 pipeline 仍误报失败。
- [x] 2. **GREEN**：按当前 Run/Task 找回唯一且未处理的 Dispatch；无候选或多候选均停止。
- [x] 3. **REFACTOR**：统一处理正常 Delivery 与已结算、无待 ACK Delivery 两条路径。
- [x] 4. **SCOPE**：核对仅修改 2 个白名单文件且不超过 300 行。
- [x] 5. **VERIFY**：定向测试、全量回归与 OpenSpec 严格校验均 Exit Code 0。

## 验证证据

- RED：唯一 succeeded Dispatch 已存在时旧 pipeline 仍返回 `report.ok == false`；结算竞态下 `worker-show` 非零时同样失败，两次目标命令均 Exit Code 1。
- GREEN：pipeline 定向测试 8/8 通过；唯一候选直接使用 `worker-list` 的完整 resource worktree ID 进入 gate，避免结算窗口的额外 show 竞态，Exit Code 0。
- SCOPE：累计 2 个实现/测试文件，182 行新增、26 行删除；Task Spec 为协调记录。
- VERIFY：全量 88 项测试、目标 change 与全量 OpenSpec 严格校验、项目检查均 Exit Code 0。
