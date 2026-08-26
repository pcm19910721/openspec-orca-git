# Task Spec: 对话式需求进入变更收尾

## 任务目标

- **目标**：核对两个实施任务的真实完成证据，更新 OpenSpec 任务清单，并为严格校验和归档建立可审计基线。
- **非目标**：不再改变用户可见行为、根规则、说明文档、测试、工具、共享契约或 Orca/Git/Worktree 生命周期。
- **对应 OpenSpec Scenario**：本任务不新增 Scenario，只维护已确认 change 的完成状态。

## 契约引用

- `types/orca_task_contract.schema.json`：只读任务合同。
- 契约状态：**只读**。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "requirement-intake-change-closure",
  "objective": "核对完成证据并更新对话式需求进入 OpenSpec 任务清单",
  "changeId": "add-conversational-requirement-intake-gates",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "specs/active/requirement-intake-change-closure.md",
    "openspec/changes/add-conversational-requirement-intake-gates/tasks.md"
  ],
  "forbiddenFiles": [
    "types/**",
    "AGENTS.md",
    "README.md",
    "docs/**",
    "tests/**",
    "tools/**",
    "所有未列入 allowedFiles 的文件"
  ],
  "checklist": ["EVIDENCE", "SCOPE", "VALIDATE", "READY"],
  "validation": [
    ["py", "-3.14", "-m", "unittest", "discover", "-s", "tests", "-v"],
    ["openspec", "validate", "add-conversational-requirement-intake-gates", "--strict", "--no-interactive"],
    ["openspec", "validate", "--all", "--strict", "--no-interactive"],
    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "tools/check-project.ps1", "-Root", ".", "-Json"]
  ]
}
```
<!-- orca-contract:end -->

机器合同是本任务的唯一执行结构；验证命令均为 argv 数组。

## Scope Lock（范围锁）

### Allowed Files

- `specs/active/requirement-intake-change-closure.md`
- `openspec/changes/add-conversational-requirement-intake-gates/tasks.md`

### Forbidden Files

- `types/**`（只读）
- `AGENTS.md`、`README.md`、`docs/**`、`tests/**`、`tools/**`
- 所有未列入 Allowed Files 的文件

### 规模预算

- 最大修改文件数：2
- 最大 diff 行数：300（新增与删除合计）

## Checklist

- [x] 1. **EVIDENCE**：核对两个 Task Spec、两次 gate 和提交记录，不把单人模式写成不存在的子 Worktree。
- [x] 2. **SCOPE**：只更新本 Task Spec 与 change 的任务清单，总 diff 不超过 300 行。
- [x] 3. **VALIDATE**：运行机器合同全部验证 argv，均取得 Exit Code 0。
- [x] 4. **READY**：确认 change 已满足归档前条件，归档动作由本任务 gate 之后的集成阶段执行。

## 自动化验证测试命令

```powershell
py -3.14 -m unittest discover -s tests -v
openspec validate add-conversational-requirement-intake-gates --strict --no-interactive
openspec validate --all --strict --no-interactive
powershell -NoProfile -ExecutionPolicy Bypass -File tools/check-project.ps1 -Root . -Json
```

- 所有命令预期退出码：0
- 实际退出码与结果：四条命令均为 0；40 项单元测试通过，change 与全量 OpenSpec 严格校验通过，项目检查无错误和警告。

## 完成证据

- 实施任务提交：`e36aed5`（根规则与治理测试）、`29b35b8`（用户与维护者说明）
- 项目 gate：两个 Task Spec 均在精确当前工作区 `E:\xiangmuguize` 通过；本次为单人模式，未创建子 Worker Worktree。
- 修改文件与 diff：2 个白名单文件，共 28 行（新增与删除合计）。
- 自动化验证：机器合同 4 条 validation 均为 Exit Code 0；项目 `gate` 通过。
- 归档状态：归档前条件已满足，待本任务 gate 与提交完成后执行。
