## 1. 根规则与治理测试

- [ ] 1.1 在用户明确授权实施后，创建只允许修改该 Task Spec、根 `AGENTS.md` 和一个治理测试文件的活跃 Task Spec；使用 `python -m tools.orca_automation check <task-spec>` 验证合同、只读契约、3~5 项 Checklist、3 文件和 300 行预算，并把 Exit Code 0 记录为完成证据。
- [ ] 1.2 先增加覆盖讨论默认状态、通俗确认单、OpenSpec 正式化门和实施确认门的规则测试并取得预期 RED，再最小更新根 `AGENTS.md` 取得 GREEN；运行定向测试及既有 AGENTS 字节复制测试，记录 RED/GREEN/REFACTOR 的命令、退出码和实际 diff 证据。

## 2. 用户与维护者说明

- [ ] 2.1 在确认现有脏工作区没有不可安全合并的重叠后，创建只允许修改该 Task Spec、根 `README.md` 和 `docs/development/README.md` 的第二个活跃 Task Spec；运行项目 `check` 并记录 Exit Code 0 和 Scope Lock 证据。
- [ ] 2.2 在 README 增加“讨论 → 通俗确认 → OpenSpec → 再确认 → 实施”的用户流程，在开发文档增加维护约定；用 UTF-8 文本断言验证六项确认信息和两道门均可见，并记录命令、Exit Code 0 与不超过 3 文件/300 行的证据。

## 3. 集成验收

- [ ] 3.1 对两个精确 worker Worktree 分别运行项目 `gate`，确认范围、契约、diff 和全部验证 argv 均为 Exit Code 0；任何失败都保留主工作区、OpenSpec archive 状态和 Worktree，不执行 integrate。
- [ ] 3.2 全部任务通过后，运行完整单元测试、`openspec validate add-conversational-requirement-intake-gates --strict --no-interactive`、`openspec validate --all --strict --no-interactive` 和 `tools/check-project.ps1 -Root .`，保存每条 Exit Code 0 证据，再按项目流程归档、合流、release 和精确清理 Worktree。
