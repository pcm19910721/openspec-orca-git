# Task Spec: Orca Worker 生命周期

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：按拓扑顺序创建 Run/Task、启动隔离 worker、等待并释放。
- **非目标**：不实现 Git commit/merge 或 CLI 参数。
- **对应 Scenario**：`派发有依赖任务`、`Worker 自报成功`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-worker-lifecycle",
  "objective": "按拓扑顺序执行 Orca 受监督 worker 生命周期",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-independent-gate"],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-m", "unittest", "tests.test_orca_automation_pipeline", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：先添加真实 Orca 命令序列测试并确认模块不存在。
- [x] GREEN：实现 Run/Task/worker/check/show/release。
- [x] REFACTOR：稳定解析公共回执、Delivery ack 并限制三次尝试。
- [x] SCOPE：核对 2 文件、合计 297 行。
- [x] VERIFY：定向 unittest Exit Code 0。

## 验证证据

- RED：流水线模块不存在，Exit Code 1。
- VERIFY：2 个生命周期测试通过，Exit Code 0。
