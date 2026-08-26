# Task Spec: Orca 自动执行预检

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：在任何 Orca 写入前验证 runtime、workspace、合同文件与 Git 基线。
- **非目标**：不创建 Run/Task/worker。
- **对应 Scenario**：`执行前置条件真实可验证`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-preflight",
  "objective": "在 Orca 写入前验证 runtime workspace 合同和 Git 基线",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-cli-client"],
  "allowedFiles": ["tools/orca_automation/preflight.py", "tests/test_orca_automation_preflight.py"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-m", "unittest", "tests.test_orca_automation_preflight", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：先添加预检测试并确认模块不存在。
- [x] GREEN：实现无副作用预检报告。
- [x] REFACTOR：错误统一为结构化诊断。
- [x] SCOPE：核对 2 文件、合计 168 行。
- [x] VERIFY：定向 unittest Exit Code 0。

## 验证证据

- RED：预检模块不存在，Exit Code 1。
- VERIFY：3 个测试全部通过，Exit Code 0。
