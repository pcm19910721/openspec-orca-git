# Task Spec: Orca 项目 CLI JSON 控制台兼容

## 任务目标

- **目标**：保证项目 CLI 的 JSON 回执在 Windows GBK 等非 Unicode 控制台上仍可输出并解析。
- **非目标**：不改变 Orca 生命周期、项目 gate/integrate 语义或命令退出码。
- **对应 Scenario**：`项目工具只提供确定性 check gate integrate`。

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-json-console-portability",
  "objective": "让项目 CLI JSON 回执兼容 Windows GBK 控制台",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "specs/active/orca-json-console-portability.md",
    "tools/orca_automation/__main__.py",
    "tests/test_orca_automation_cli.py"
  ],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_cli", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec、CLI JSON 输出边界及其定向测试。
- Forbidden：共享契约、Orca 资源管理、gate/integrate 动作及其余文件。
- 预算：3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：GBK 严格输出包含 `✓` 的 JSON 时旧实现触发 `UnicodeEncodeError`，Exit Code 1。
- [x] 2. **GREEN**：JSON 回执仅输出 ASCII 安全字符，同时保留完整 Unicode 值。
- [x] 3. **REFACTOR**：不修改命令行为、错误结构或退出码。
- [x] 4. **SCOPE**：gate 确认仅修改 3 个白名单文件、64 行。
- [x] 5. **VERIFY**：GBK 子进程、89 项测试、全量 OpenSpec strict、项目检查与 diff check 均 Exit Code 0。
