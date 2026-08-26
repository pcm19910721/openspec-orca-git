# Task Spec: Orca 合同模板与回归测试

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让标准模板可被机器读取，并固定合同拒绝规则。
- **非目标**：不执行 Orca、不改变合同 Schema。
- **对应 Scenario**：`orca-automation / 合法 Task Spec`、`Task Spec 越界`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-contract-tests",
  "objective": "让标准模板可被机器读取并固定合同拒绝规则",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-automation-contract"],
  "allowedFiles": [
    "specs/templates/task_spec.template.md",
    "tests/test_orca_automation_contract.py"
  ],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-m", "unittest", "tests.test_orca_automation_contract", "-v"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：先新增测试并确认旧模板解析失败。
- [x] GREEN：升级模板机器合同。
- [x] REFACTOR：保持合同校验器接口精简。
- [x] SCOPE：核对 2 文件、合计 165 行。
- [x] VERIFY：定向 unittest Exit Code 0。

## 验证证据

- RED：旧模板缺少机器合同标记，4 个测试中 1 个错误，Exit Code 1。
- VERIFY：4 个测试全部通过，Exit Code 0。
