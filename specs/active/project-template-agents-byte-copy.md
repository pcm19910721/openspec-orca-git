# Task Spec: AGENTS 模板字节保真

## 任务目标

- **目标**：跨 Windows worktree 行尾配置复制根 `AGENTS.md` 时保持字节完全一致并继续幂等。
- **非目标**：不改变其他模板身份渲染、Orca 生命周期、OpenSpec 或共享契约。
- **对应 Scenario**：`生成唯一代理规则`、`重复应用`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "project-template-agents-byte-copy",
  "objective": "保持根 AGENTS 模板复制的字节和行尾完全一致",
  "changeId": "initialize-lightweight-spec-tdd-foundation",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": [
    "specs/active/project-template-agents-byte-copy.md",
    "tools/project_template.py",
    "tests/test_project_template.py"
  ],
  "forbiddenFiles": ["types/**", "tools/orca_automation/**", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_project_template", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：本 Task Spec、项目模板实现及其定向测试。
- Forbidden：共享契约、Orca 项目 CLI、OpenSpec 内容及其余文件。
- 预算：3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：CRLF 根 AGENTS 被旧模板归一化为 LF，字节保真测试 Exit Code 1。
- [x] 2. **GREEN**：AGENTS 源读取与目标比较保留原始换行。
- [x] 3. **REFACTOR**：其他模板仍使用既有身份渲染和 LF 原子写入。
- [x] 4. **SCOPE**：仅修改 3 个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：定向测试 Exit Code 0；feature/master 全量测试由 coordinator 合流前后执行。
