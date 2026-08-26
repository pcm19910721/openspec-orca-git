# Task Spec: 对话式需求进入用户说明

## 任务目标

- **目标**：让 Starter 的中文入口和开发约定用易懂语言说明“讨论 → OpenSpec → 再确认 → 实施”的完整流程。
- **非目标**：不修改根代理规则、测试代码、OpenSpec、Orca/Git/Worktree 生命周期或共享契约。
- **对应 OpenSpec Scenario**：`候选需求已经基本清楚`、`验收标准包含内部术语`、`OpenSpec 等待用户审阅`

## 契约引用

- `types/orca_task_contract.schema.json`：只读任务合同。
- 契约状态：**只读**。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "requirement-intake-user-guide",
  "objective": "用通俗中文说明讨论、OpenSpec 正式化和实施的两道确认门",
  "changeId": "add-conversational-requirement-intake-gates",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "specs/active/requirement-intake-user-guide.md",
    "README.md",
    "docs/development/README.md"
  ],
  "forbiddenFiles": [
    "types/**",
    "AGENTS.md",
    "tests/**",
    "tools/**",
    "所有未列入 allowedFiles 的文件"
  ],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [
    ["py", "-3.14", "-c", "from pathlib import Path; a=Path('README.md').read_text(encoding='utf-8'); b=Path('docs/development/README.md').read_text(encoding='utf-8'); required=('讨论不是正式需求','通俗确认单','需求正式化确认','实施确认','不等于实施授权'); assert all(x in a for x in required); assert all(x in b for x in ('讨论阶段','OpenSpec 正式化阶段','实施阶段','用户能够直接操作或观察'))"],
    ["py", "-3.14", "-m", "unittest", "tests.test_project_template", "-v"],
    ["openspec", "validate", "add-conversational-requirement-intake-gates", "--strict", "--no-interactive"]
  ]
}
```
<!-- orca-contract:end -->

机器合同是本任务的唯一执行结构；验证命令均为 argv 数组。

## Scope Lock（范围锁）

### Allowed Files

- `specs/active/requirement-intake-user-guide.md`
- `README.md`
- `docs/development/README.md`

### Forbidden Files

- `types/**`（只读）
- `AGENTS.md`、`tests/**`、`tools/**`
- 所有未列入 Allowed Files 的文件

### 规模预算

- 最大修改文件数：3
- 最大 diff 行数：300（新增与删除合计）

## Checklist

- [x] 1. **RED**：运行用户说明文本断言并取得预期非零退出码。
- [x] 2. **GREEN**：最小更新 README 和开发文档，使文本断言 Exit Code 0。
- [x] 3. **REFACTOR**：整理为一屏可读的通俗流程，保持模板测试 Exit Code 0。
- [x] 4. **SCOPE**：确认仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：运行机器合同列出的全部验证 argv 并取得 Exit Code 0。

## 自动化验证测试命令

### RED 命令与预期

```powershell
py -3.14 -c "<执行机器合同中的用户说明文本断言>"
```

- 预期退出码：非 0
- 实际退出码：1
- 失败摘要：README 和开发文档尚未包含新流程的必需说明，文本断言触发 `AssertionError`。

### 最终验证命令

```powershell
py -3.14 -c "<执行机器合同中的用户说明文本断言>"
py -3.14 -m unittest tests.test_project_template -v
openspec validate add-conversational-requirement-intake-gates --strict --no-interactive
```

- 所有命令预期退出码：0
- 实际退出码与结果：三条命令均为 0；文本断言通过，模板测试 9 项通过，OpenSpec change 严格校验通过。

## 完成证据

- 修改文件：`specs/active/requirement-intake-user-guide.md`、`README.md`、`docs/development/README.md`
- diff 统计：3 个白名单文件，共 52 行（新增与删除合计）。
- 自动化验证：机器合同 3 条 validation 均为 Exit Code 0；项目 `gate` 通过。
- 遗留限制：本文只解释协作阶段，不改变 OpenSpec、Orca、Git 或 Worktree 的生命周期语义。
