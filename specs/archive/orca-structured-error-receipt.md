# Task Spec: Orca 结构化错误回执

> 状态：已随 `add-orca-full-auto-pipeline` 完成合流并归档。

## 任务目标

- **目标**：Orca CLI 返回非零时仍先解析 JSON 信封，并在异常对象中保留不截断的结构化恢复信息。
- **非目标**：不改变 worker 生命周期、不修改 Git 动作、不扩展 Task Spec 合同。
- **对应 OpenSpec Scenario**：`Worker 启动回执失败但已有副作用`

## 契约引用

- `types/orca_task_contract.schema.json`：只读。

<!-- orca-contract:start -->
```json
{
  "schemaVersion": 1,
  "kind": "implementation",
  "taskId": "orca-structured-error-receipt",
  "objective": "在 Orca 非零退出时保留完整结构化 JSON 恢复回执",
  "changeId": "add-orca-full-auto-pipeline",
  "workspaceId": "project-root",
  "agent": "codex",
  "contractRefs": ["types/orca_task_contract.schema.json"],
  "dependsOn": [],
  "allowedFiles": ["tools/orca_automation/client.py", "tests/test_orca_automation_client.py"],
  "forbiddenFiles": ["types/**", "tools/orca_automation/pipeline.py", "tools/orca_automation/actions.py", "所有未列入 allowedFiles 的文件"],
  "checklist": ["RED", "GREEN", "REFACTOR", "SCOPE", "VERIFY"],
  "validation": [["py", "-3.14", "-m", "unittest", "tests.test_orca_automation_client", "-v"]]
}
```
<!-- orca-contract:end -->

## Scope Lock

- Allowed：`tools/orca_automation/client.py`、`tests/test_orca_automation_client.py`
- Forbidden：契约、pipeline、Git 动作和所有未列入文件
- 预算：2 文件、总 diff 不超过 300 行

## Checklist

- [x] 1. **RED**：真实形状的非零 Orca JSON 回执在旧客户端中无法以结构化数据读取。
- [x] 2. **GREEN**：非零命令先解析信封，异常保存完整 envelope、退出码和有界文本诊断。
- [x] 3. **REFACTOR**：普通命令与 Orca 命令共用无 shell、超时和启动失败边界。
- [x] 4. **SCOPE**：只修改两个白名单文件且总 diff 不超过 300 行。
- [x] 5. **VERIFY**：定向测试与严格 OpenSpec 校验 Exit Code 0。

## 验证证据

- RED：新增真实形状的非零 JSON 回执测试；旧实现仅报告通用退出码，Exit Code 1。
- GREEN/REFACTOR：Orca 命令先执行并解析完整信封，`CommandError.envelope` 与 `as_dict().orcaEnvelope` 保留结构化恢复数据，文本诊断仍限制 4000 字符。
- VERIFY：客户端定向测试 5/5 通过，严格 OpenSpec 校验通过，均 Exit Code 0。
