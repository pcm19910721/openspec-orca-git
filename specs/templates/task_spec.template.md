# Task Spec: <任务名称>

> 复制本文件到 `specs/active/<kebab-case-task-name>.md` 后填写。普通子任务不得修改模板本身。
> 必须同步替换下方机器合同；固定标记和 JSON fence 不得删除或复制。

## 任务目标

- **目标**：<一个可独立验收的结果>
- **非目标**：<明确不做的事项>
- **对应 OpenSpec Scenario**：<change/spec 路径与 Scenario 名称>

## 契约引用

- `types/<contract-file>.ts`：<使用的类型或接口>
- 契约状态：**只读**

如果需要修改契约，停止本任务并建立独立的契约变更 Task Spec。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "example-task",
  "objective": "交付一个可独立验收的结果",
  "changeId": "example-change",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/api_contract.ts"],
  "dependsOn": [],
  "allowedFiles": ["src/example.ts", "tests/example.test.ts"],
  "forbiddenFiles": ["types/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [
    ["npm", "test", "--", "tests/example.test.ts"]
  ]
}
```
<!-- orca-contract:end -->

机器合同是 Orca 自动执行入口读取的唯一任务结构；下方人读内容必须与其一致。验证命令只能使用 argv 数组，不得填写 shell 命令字符串。

## Scope Lock（范围锁）

### Allowed Files

> 只能列出 1~3 个精确文件；新建文件也计入。

- `<allowed/file-1>`
- `<allowed/file-2>`

### Forbidden Files

- `types/**`（普通实现任务只读）
- `<explicitly-forbidden-path>`
- 所有未列入 Allowed Files 的文件

### 规模预算

- 最大修改文件数：3
- 最大 diff 行数：300（新增与删除合计）

## Checklist（仅保留 3~5 项）

- [ ] 1. **RED**：新增或确认目标 Scenario 的失败测试，并记录非零退出码。
- [ ] 2. **GREEN**：完成最小实现，使同一测试返回 Exit Code 0。
- [ ] 3. **REFACTOR**：整理实现并保持相关测试 Exit Code 0。
- [ ] 4. **SCOPE**：核对实际修改仅位于 Allowed Files，且不超过 3 文件/300 行。
- [ ] 5. **VERIFY**：运行下列全部自动化验证，确认 Exit Code 0。

## 自动化验证测试命令

### RED 命令与预期

```powershell
<command-that-must-initially-fail>
```

- 预期退出码：非 0
- 实际退出码：<填写>
- 失败摘要：<填写>

### 最终验证命令

```powershell
<targeted-test-command>
<broader-regression-command>
openspec validate --all --strict --no-interactive
```

- 所有命令预期退出码：0
- 实际退出码与结果：<逐条填写>

## 完成证据

- 修改文件：<列出实际文件>
- diff 统计：<文件数、增加行、删除行>
- 自动化验证：<命令、退出码、结果>
- 遗留限制：<没有则写“无”>
