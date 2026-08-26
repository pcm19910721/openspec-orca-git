# Task Spec: Orca CLI 窄客户端

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：以无 shell 的 argv 调用封装 Orca、Git 和验证命令。
- **非目标**：不创建 Run/Task，不实现流水线。
- **对应 Scenario**：`Orca 生命周期使用公共编排接口`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-cli-client",
  "objective": "提供无 shell 的 Orca Git 和验证命令客户端",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-contract-tests"],
  "allowedFiles": ["tools/orca_automation/client.py", "tests/test_orca_automation_client.py"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-m", "unittest", "tests.test_orca_automation_client", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：先添加客户端测试并确认模块不存在。
- [x] GREEN：实现 Orca JSON 与普通命令调用。
- [x] REFACTOR：统一有界输出和错误结构。
- [x] SCOPE：核对 2 文件、合计 136 行。
- [x] VERIFY：定向 unittest Exit Code 0。

## 验证证据

- RED：客户端模块不存在，Exit Code 1。
- VERIFY：4 个测试全部通过，Exit Code 0。
