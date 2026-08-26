# Task Spec: Orca 跨 Run worktree 名称隔离

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：不同 Orca Run 执行同一 Task 时生成不同的 child worktree 名称，允许保留失败现场后再次执行。
- **非目标**：不删除旧 worktree、不改变 Git base、不改变 Task 重试预算。
- **对应 OpenSpec Scenario**：`第三次尝试失败`、`全自动执行遵循确定性的 Orca 生命周期`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-worktree-name-isolation",
  "objective": "使同一 Task 在不同 Run 中使用可追溯且不冲突的 worktree 名称",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/pipeline.py", "tests/test_orca_automation_pipeline.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_pipeline", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`tools/orca_automation/pipeline.py`、`tests/test_orca_automation_pipeline.py`
- Forbidden：契约、Git 动作模块及所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [x] 1. **RED**：证明两个 Run 当前会请求相同的 child worktree 名称。
- [x] 2. **GREEN**：名称加入当前 Run 的稳定短后缀。
- [x] 3. **REFACTOR**：保持同一 Run 内 attempt 序号清晰且不使用路径字符。
- [x] 4. **SCOPE**：仅修改 2 个白名单文件且不超过 300 行。
- [x] 5. **VERIFY**：定向测试与全量回归均 Exit Code 0。

## 验证证据

- RED：两个不同 Run 均生成 `first-a1`，断言失败，Exit Code 1。
- GREEN：pipeline 定向测试 4/4 通过，Exit Code 0。
- SCOPE：2 个实现/测试文件，20 行新增、3 行删除；Task Spec 为协调记录。
- VERIFY：全量 84 项测试、OpenSpec 4/4 严格校验、项目检查均 Exit Code 0。
