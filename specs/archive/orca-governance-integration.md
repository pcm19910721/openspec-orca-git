# Task Spec: Orca 自动化治理接入

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：让根规则、控制清单和生命周期文档指向真实自动入口。
- **非目标**：不修改运行实现或正式 spec。
- **对应 Scenario**：`project-governance / Orca 使用完整监督生命周期`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-governance-integration",
  "objective": "让根规则控制清单和生命周期文档使用真实 Orca 自动入口",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-automation-docs"],
  "allowedFiles": ["AGENTS.md", "control/projects.json", "docs/operations/orca-lifecycle.md"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-c", "from pathlib import Path; s=Path('docs/operations/orca-lifecycle.md').read_text(encoding='utf-8'); assert '本母版不自动创建代理' not in s and 'tools.orca_automation' in s"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：旧生命周期仍声明不自动创建代理，验证命令非零。
- [x] GREEN：接入真实入口和验证清单。
- [x] REFACTOR：明确 `--merge` 是本地提交合流授权而非 push/reset 授权。
- [x] SCOPE：核对 3 文件，实际新增不足 30 行。
- [x] VERIFY：治理文本与控制清单检查 Exit Code 0。

## 验证证据

- RED：旧生命周期仍声明不自动创建代理，Exit Code 1。
- VERIFY：旧声明移除、自动入口存在、清单合法，Exit Code 0。
