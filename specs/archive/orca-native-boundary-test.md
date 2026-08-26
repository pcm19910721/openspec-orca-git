# Task Spec: Orca 原生边界回归测试

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：固定 Python 中不存在 Orca 生命周期状态机且 CLI 仅暴露 check/gate/integrate。
- **非目标**：不修改实现、文档或共享契约。
- **对应 Scenario**：`Orca 原生资源是运行态唯一事实源`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-native-boundary-test",
  "objective": "回归验证 Python 不拥有 Orca 生命周期且 CLI 仅有确定性子命令",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-pipeline-remove", "orca-project-process-client"],
  "allowedFiles": ["tests/test_orca_native_boundary.py"],
  "forbiddenFiles": ["types/**", "tools/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["BOUNDARY", "COMMANDS", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_native_boundary", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] 1. **BOUNDARY**：扫描 Python 源码拒绝 Orca orchestration/wait/retry/release/cleanup 语义。
- [x] 2. **COMMANDS**：验证 CLI 仅有 check、gate、integrate 子命令。
- [x] 3. **SCOPE**：只新增 1 个白名单测试文件且 diff 不超过 300 行。
- [x] 4. **VERIFY**：2 项定向回归测试 Exit Code 0；全量 82 项测试 Exit Code 0。
