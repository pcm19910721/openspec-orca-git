# define-supervised-execution-contract 归档前验收记录

状态：`COORDINATOR_ACCEPTANCE_PENDING`

本文件是归档前审查记录，不是 OpenSpec 制品，也不替代 coordinator 的明确验收决定。

## 本 change 可验收边界

- Task Contract 编解码、结构/修订/依赖校验。
- Scope Lock、证据门禁、预算/硬停止、恢复和状态转换的纯决策输出。
- 状态转换同时生成 Audit Event，纯追加动作返回新的不可变事件序列。
- 只读 manifest/最终路径适配器和合同 dry-run。

`PAUSED`、`ESCALATED`、`DONE`、`retry_allowed=False`、`preserve_workspace=True` 和 Audit Event 都是交给未来执行器或持久化适配器消费的领域输出。当前实现不会冻结外部写入、停止进程、持久化 Task/证据/事件、管理 worktree、提交、合并或调度；不得据此宣称外部执行闭环完成。

## 技术门禁

| 命令 | 当前结果 |
|---|---|
| `python -m unittest tests.test_supervised_execution_state_machine tests.test_supervised_execution_traceability -v` | 退出码 0，13 项通过；首次运行曾因动作目录未纳入文档追踪而失败，补入追踪范围后通过 |
| `python -m unittest discover -s tests -v` | 退出码 0，61 项通过 |
| `openspec validate define-supervised-execution-contract --strict --no-interactive` | 退出码 0，change valid |
| `openspec validate --all --strict --no-interactive` | 退出码 0，2 项通过、0 失败 |
| `.\tools\check-project.ps1 -Root .` | 退出码 0；OpenSpec 1.10.0，严格校验通过，Orca 可用，Gemini 未安装且允许 |

## Coordinator 归档门禁

- [ ] 对照全部 Requirement/Scenario 接受纯决策行为。
- [ ] 确认规范、实现和文档均未冒充外部执行或持久化闭环。
- [ ] 接受外部执行器、Git/worktree、Orca、调度和持久化由后续独立 changes 实现。
- [ ] 明确授权归档。

当前未执行归档，也未提交、创建 remote 或推送。
