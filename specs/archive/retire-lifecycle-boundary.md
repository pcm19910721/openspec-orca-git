# Task Spec: 建立并最终收口 Orca 原生边界回归测试

> 状态：已随 `retire-local-python-lifecycle` 完成并归档。

## 任务目标

- **目标**：建立并最终收口 Orca 原生边界回归测试。
- **非目标**：不修改 Orca 本体，不调用 Orca，不修改共享契约或白名单外文件。
- **对应 Scenario**：`仓库不存在本地生命周期回退`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{"schemaVersion":1,"kind":"implementation","taskId":"retire-lifecycle-boundary","objective":"建立并最终收口 Orca 原生边界回归测试","changeId":"retire-local-python-lifecycle","workspaceId":"project-root","agent":"codex","contractRefs":["types/orca_task_contract.schema.json"],"dependsOn":[],"allowedFiles":["specs/active/retire-lifecycle-boundary.md","tests/test_orca_native_boundary.py","tests/test_orca_automation_native_boundary.py"],"forbiddenFiles":["types/**","tools/orca_automation/**","openspec/changes/archive/**","specs/archive/**","所有未列入 allowedFiles 的文件"],"checklist":["RED","REMOVE","GREEN","VERIFY"],"validation":[["python","-m","unittest","tests.test_orca_automation_native_boundary","-v"]]}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：仅限合同中逐项列出的精确文件。
- Forbidden：共享契约、保留的 Orca 确定性门禁、历史 archive 及所有未列入文件。
- 预算：最多 3 个文件，总 diff 不超过 300 行。

## Checklist

- [x] 1. **RED**：旧 package 与缺失无回退声明使边界测试 Exit Code 1。
- [x] 2. **REMOVE**：旧实现、入口、测试和现行引用均按依赖 Task Specs 退役。
- [x] 3. **GREEN**：边界测试移入控制面测试模式并全部通过。
- [x] 4. **VERIFY**：定向边界测试 Exit Code 0。
