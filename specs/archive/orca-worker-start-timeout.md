# Task Spec: Orca worker-start 启动窗口

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：为 `worker-start` 同时设置 Orca 内部与外层进程的有界启动超时，避免 Dispatch 已创建却被 60 秒默认窗口误报失败。
- **非目标**：不无限等待、不吞掉真实启动失败、不改变 worker 的任务执行预算。
- **对应 OpenSpec Scenario**：`全自动执行遵循确定性的 Orca 生命周期`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-worker-start-timeout",
  "objective": "显式协调 worker-start 内外两层的有界启动超时",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/client.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_pipeline", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`tools/orca_automation/pipeline.py`、`tests/test_orca_automation_pipeline.py`
- Forbidden：契约、ProcessClient 及所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [x] 1. **RED**：证明 worker-start 未显式传入内外层启动超时。
- [x] 2. **GREEN**：内部超时限制在 60 秒至 5 分钟，外层多保留 30 秒收尾。
- [x] 3. **REFACTOR**：等待消息的超时语义保持不变。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件且不超过 300 行。
- [x] 5. **VERIFY**：定向测试与全量回归均 Exit Code 0。

## 验证证据

- RED：测试确认 `worker-start` argv 中不存在 `--timeout-ms`，Exit Code 1。
- GREEN：pipeline 定向测试 5/5 通过，Exit Code 0。
- SCOPE：2 个实现/测试文件，18 行新增、2 行删除；Task Spec 为协调记录。
- VERIFY：全量 85 项测试、OpenSpec 4/4 严格校验、项目检查均 Exit Code 0。
