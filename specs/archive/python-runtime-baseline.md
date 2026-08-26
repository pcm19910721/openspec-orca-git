# Task Spec: Python 运行时基线

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：把项目实际最低 Python 版本和 Windows 验证入口写准确。
- **非目标**：不重构旧合同内核、不安装 Python。
- **对应 Scenario**：`执行前置条件真实可验证`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "python-runtime-baseline",
  "objective": "明确项目实际最低 Python 版本和 Windows 验证入口",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": ["orca-governance-integration"],
  "allowedFiles": ["docs/development/README.md", "README.md"],
  "forbiddenFiles": ["types/**", "tools/supervised_execution/**"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["python", "-c", "from pathlib import Path; assert 'Python 3.10' in Path('docs/development/README.md').read_text(encoding='utf-8')"]]
}
```
<!-- orca-contract:end -->

## Checklist

- [x] RED：文档只写 Python 3，未反映全量测试实际要求。
- [x] GREEN：声明 Python 3.10+。
- [x] REFACTOR：记录当前 Windows launcher 可用命令。
- [x] SCOPE：核对 2 文件，实际新增 4 行。
- [x] VERIFY：版本文本检查 Exit Code 0。

## 验证证据

- RED：版本要求缺失，Exit Code 1。
- VERIFY：Python 3.10+ 文本检查通过，Exit Code 0。
