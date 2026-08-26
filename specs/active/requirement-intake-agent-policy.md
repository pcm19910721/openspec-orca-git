# Task Spec: 对话式需求进入根规则

## 任务目标

- **目标**：让唯一根 `AGENTS.md` 明确区分讨论、OpenSpec 正式化与实施，并用自动化测试锁定两道确认门和通俗确认单。
- **非目标**：不修改用户文档、OpenSpec 制品、Orca/Git/Worktree 生命周期或共享契约。
- **对应 OpenSpec Scenario**：`用户描述遇到的问题`、`候选需求已经基本清楚`、`用户明确要求整理成 OpenSpec`、`用户确认并要求开始实施`

## 契约引用

- `types/orca_task_contract.schema.json`：只读任务合同。
- 契约状态：**只读**。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "requirement-intake-agent-policy",
  "objective": "在根 AGENTS 建立讨论、OpenSpec 正式化和实施的两道确认门",
  "changeId": "add-conversational-requirement-intake-gates",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "specs/active/requirement-intake-agent-policy.md",
    "AGENTS.md",
    "tests/test_requirement_intake_policy.py"
  ],
  "forbiddenFiles": [
    "types/**",
    "README.md",
    "docs/**",
    "tools/**",
    "所有未列入 allowedFiles 的文件"
  ],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [
    ["py", "-3.14", "-m", "unittest", "tests.test_requirement_intake_policy", "-v"],
    ["py", "-3.14", "-m", "unittest", "tests.test_project_template", "-v"],
    ["openspec", "validate", "add-conversational-requirement-intake-gates", "--strict", "--no-interactive"]
  ]
}
```
<!-- orca-contract:end -->

机器合同是本任务的唯一执行结构；验证命令均为 argv 数组。

## Scope Lock（范围锁）

### Allowed Files

- `specs/active/requirement-intake-agent-policy.md`
- `AGENTS.md`
- `tests/test_requirement_intake_policy.py`

### Forbidden Files

- `types/**`（只读）
- `README.md`、`docs/**`、`tools/**`
- 所有未列入 Allowed Files 的文件

### 规模预算

- 最大修改文件数：3
- 最大 diff 行数：300（新增与删除合计）

## Checklist

- [x] 1. **RED**：增加根规则合同测试并取得预期非零退出码。
- [x] 2. **GREEN**：最小更新根 `AGENTS.md`，使定向测试 Exit Code 0。
- [x] 3. **REFACTOR**：整理规则表达，保持定向测试和 AGENTS 字节复制测试 Exit Code 0。
- [x] 4. **SCOPE**：确认仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：运行机器合同列出的全部验证 argv 并取得 Exit Code 0。

## 自动化验证测试命令

### RED 命令与预期

```powershell
py -3.14 -m unittest tests.test_requirement_intake_policy -v
```

- 预期退出码：非 0
- 实际退出码：1
- 失败摘要：根 `AGENTS.md` 尚无需求讨论门禁，3 项合同测试出现 8 个断言失败和 1 个缺失标题错误。

### 最终验证命令

```powershell
py -3.14 -m unittest tests.test_requirement_intake_policy -v
py -3.14 -m unittest tests.test_project_template -v
openspec validate add-conversational-requirement-intake-gates --strict --no-interactive
```

- 所有命令预期退出码：0
- 实际退出码与结果：定向策略测试 3 项、模板测试 9 项和 change 严格校验均为 Exit Code 0。

## 完成证据

- 修改文件：本 Task Spec、`AGENTS.md`、`tests/test_requirement_intake_policy.py`。
- diff 统计：3 个白名单文件，新增 71 行、删除 12 行，总 diff 83 行。
- 自动化验证：机器合同中的 3 条 argv 均 Exit Code 0；RED 命令 Exit Code 1。
- 遗留限制：用户入口文档由后续独立 Task Spec 更新。
