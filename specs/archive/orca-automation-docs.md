# Task Spec: Orca 自动化运行入口文档

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：记录真实 CLI、权限层级、Git 基线和失败保留行为。
- **非目标**：不改变执行代码或旧合同内核。
- **对应 Scenario**：`仅执行预检`、`验收通过但未授权合流`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-automation-docs",
  "objective": "记录 Orca 自动化真实入口权限层级和恢复边界",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-merge-cli"],
  "allowedFiles": ["docs/operations/orca-automation.md", "docs/operations/README.md", "README.md"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-c", "from pathlib import Path; p=Path('docs/operations/orca-automation.md'); assert p.is_file() and 'worker-start' in p.read_text(encoding='utf-8')"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：文档入口不存在时验证命令返回非零。
- [x] GREEN：新增运行手册并链接入口。
- [x] REFACTOR：删除与旧人工流程重复的表述。
- [x] SCOPE：核对 3 文件，实际新增不足 100 行。
- [x] VERIFY：文档自动检查 Exit Code 0。

## 验证证据

- RED：运行手册不存在，Exit Code 1。
- VERIFY：入口文件及 `worker-start` 生命周期检查通过，Exit Code 0。
