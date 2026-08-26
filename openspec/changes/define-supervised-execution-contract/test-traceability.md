# supervised-execution 测试追踪矩阵

本矩阵以 change spec 的 Scenario 标题为稳定键。所有入口均为自动化 `unittest`；`tests.test_supervised_execution_traceability` 会同时检查 Scenario 无遗漏、Requirement 至少一个入口、测试方法真实存在。

| Scenario | Requirement | 自动化入口 | 完成证据 |
|---|---|---|---|
| `缺少执行边界` | Task Contract 完整且可修订 | `tests.test_supervised_execution_contract.TaskContractValidationTests.test_required_boundaries_and_unknown_workspace_are_rejected` | 字段级诊断 |
| `修改已派发合同` | Task Contract 完整且可修订 | `tests.test_supervised_execution_contract.TaskContractValidationTests.test_dispatched_revision_is_immutable_and_revision_cannot_regress` | 不可变旧修订与更高修订 |
| `依赖形成环` | 任务切片有界且依赖可判定 | `tests.test_supervised_execution_contract.TaskContractValidationTests.test_dependency_cycle_reports_the_task_chain` | 完整环链路 |
| `并行写入范围冲突` | 任务切片有界且依赖可判定 | `tests.test_supervised_execution_scope_lock.WriteScopeAnalysisTests.test_parent_child_paths_conflict` | 冲突路径与 Task ID |
| `验收场景无证据来源` | 任务切片有界且依赖可判定 | `tests.test_supervised_execution_contract.TaskContractValidationTests.test_scenario_without_evidence_and_unknown_reference_are_rejected` | 缺失映射诊断 |
| `规范化路径越界` | Scope Lock 默认拒绝越界操作 | `tests.test_supervised_execution_scope_lock.ScopeLockTests.test_absolute_parent_and_unannounced_paths_are_denied` | 绝对路径与上级跳转拒绝 |
| `触碰受保护基线` | Scope Lock 默认拒绝越界操作 | `tests.test_supervised_execution_scope_lock.ScopeLockTests.test_protected_baseline_is_preserved_without_explicit_authorization` | 受保护路径升级证据 |
| `请求扩大范围` | Scope Lock 默认拒绝越界操作 | `tests.test_supervised_execution_scope_lock.ScopeLockTests.test_scope_expansion_requires_coordinator_and_higher_revision` | 原地拒绝与授权新修订 |
| `缺陷修复没有失败证据` | 验证门禁按任务类型要求证据 | `tests.test_supervised_execution_verification_stop.VerificationGateTests.test_behavior_and_defect_require_ordered_red_green_evidence` | 缺失红灯诊断 |
| `非代码变更使用严格检查` | 验证门禁按任务类型要求证据 | `tests.test_supervised_execution_verification_stop.VerificationGateTests.test_non_code_accepts_strict_checker_or_manual_evidence` | 严格检查器退出状态 |
| `重复失败达到预算` | 安全止损区分违规与预算耗尽 | `tests.test_supervised_execution_verification_stop.StopPolicyTests.test_budget_boundaries_pause_for_time_attempt_and_repeated_failure` | 指纹计数达到上限并暂停 |
| `发生硬停止` | 安全止损区分违规与预算耗尽 | `tests.test_supervised_execution_verification_stop.StopPolicyTests.test_every_hard_stop_escalates_without_cleanup` | 升级、保留现场、无清理动作 |
| `coordinator 恢复任务` | 安全止损区分违规与预算耗尽 | `tests.test_supervised_execution_state_machine.StateMachineTests.test_recovery_requires_explicit_coordinator_basis` | 显式决定或更高修订 |
| `worker 回报完成` | 状态转换和审计证据可追踪 | `tests.test_supervised_execution_state_machine.StateMachineTests.test_worker_completion_goes_to_verifying_and_never_directly_done` | worker 只到 VERIFYING |
| `coordinator 验收通过` | 状态转换和审计证据可追踪 | `tests.test_supervised_execution_state_machine.StateMachineTests.test_done_requires_coordinator_acceptance` | coordinator 验收门禁 |
| `非法状态转换` | 状态转换和审计证据可追踪 | `tests.test_supervised_execution_state_machine.StateMachineTests.test_aborted_is_terminal` | 拒绝转换并保持原状态 |
| `仅校验合同` | 领域动作不冒充外部执行 | `tests.test_supervised_execution_ports_adapters_dry_run.AdapterAndDryRunTests.test_dry_run_reports_cycle_and_scope_conflict_without_mutation` | workspace 与代理状态前后相同 |
| `纯决策不等于外部状态改变` | 领域动作不冒充外部执行 | `tests.test_supervised_execution_state_machine.StateMachineTests.test_pure_decision_does_not_persist_or_change_external_state` | 返回目标状态和事件但外部状态、输入事件序列不变 |
