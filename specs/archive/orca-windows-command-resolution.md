# Task Spec: Windows 项目命令解析

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让确定性项目命令在 Windows 上通过 PATH 解析 npm `.CMD` shim，修复 `integrate` 无法启动 `openspec`。
- **非目标**：不改变 Orca 生命周期、OpenSpec 归档顺序、Git 合流语义或共享契约。
- **对应 Scenario**：`完整成功闭环`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-windows-command-resolution",
  "objective": "在 Windows 上解析 PATH 中的可执行命令 shim",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-project-integrate-action"],
  "allowedFiles": [
    "specs/active/orca-windows-command-resolution.md",
    "tools/orca_automation/client.py",
    "tests/test_orca_automation_client.py"
  ],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_client", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec、通用进程边界与其定向单测。
- Forbidden：契约、OpenSpec 行为、Orca 生命周期、Git/OpenSpec integrate 动作及其余文件。
- 预算：3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：未解析的 `project-tool.cmd` 在 Windows 默认 runner 中以 Exit Code 1 失败。
- [x] 2. **GREEN**：仅在 Windows 为 argv[0] 解析 PATH 中的精确可执行 shim。
- [x] 3. **REFACTOR**：保持 shell=False、argv 边界和非生命周期语义，定向测试 Exit Code 0。
- [x] 4. **SCOPE**：仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：定向单测 Exit Code 0；真实 integrate 由 coordinator 在提交后重试。
