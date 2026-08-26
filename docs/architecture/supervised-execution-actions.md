# 受监督执行动作边界

`tools/supervised_execution/` 是规则的可执行校验层，不是调度器。规范性行为仍以 OpenSpec 为事实源；这里的每个动作只把不可变输入转换为不可变结果，或通过一个明确端口完成一种外部读取/存储能力。

## 细粒度动作目录

| 动作 | 规范入口 | 输入 → 输出 | 外部副作用 |
|---|---|---|---|
| 合同解码/编码 | `contract_codec.py` | JSON/字典 ↔ `TaskContract` | 无 |
| 单合同校验 | `contract_validation.py` | `TaskContract` → `Diagnostic[]` | 无 |
| 修订校验 | `revision_validation.py` | 新旧合同 → `Diagnostic[]` | 无 |
| 依赖校验 | `dependency_validation.py` | 合同集合 → 依赖诊断 | 无 |
| 路径规范化 | `path_policy.py` | 路径文本 → 规范化相对路径 | 无 |
| 写范围分析 | `scope_analysis.py` | 两个/多个写范围 → 并行决策 | 无 |
| 操作授权 | `scope_authorization.py` | Scope Lock + 已解析路径 → 授权决策 | 无 |
| 扩围授权 | `scope_expansion.py` | 当前锁 + 候选修订 → 扩围决策 | 无 |
| 验证证据判断 | `verification.py` | 合同 + 证据 → 验收决策 | 无 |
| 失败指纹 | `failure_fingerprint.py` | 失败摘要 → 稳定指纹 | 无 |
| 预算判断 | `budget_policy.py` | 预算 + 使用量 → 暂停/继续决策 | 无 |
| 硬停止判断 | `hard_stop_policy.py` | 硬停止原因 → 升级决策 | 无 |
| 恢复判断 | `recovery_policy.py` | 状态 + 授权 → 恢复决策 | 无 |
| 状态转换 | `transition_policy.py` | 转换请求 → 新状态 + 审计事件 | 无 |
| 审计追加 | `audit_log.py` | 旧事件序列 + 新事件 → 新序列 | 无 |

`domain.py`、`scope_types.py`、`stop_types.py` 和 `lifecycle_types.py` 只定义共享值；`decoding.py` 只提供字段级 JSON 解码原语。它们不是流程入口。

## 输出语义

- 授权或验证的“拒绝”是领域决定，不代表存在一个已被核心拦截的外部文件操作或完成请求。
- `PAUSED`、`ESCALATED`、`DONE` 是目标状态决策，不等于外部状态已经改变。
- `retry_allowed=False` 和 `preserve_workspace=True` 是未来执行器必须兑现的指令；当前动作不会冻结写入、停止进程或保存现场。
- `transition_task` 生成 Audit Event，`append_audit_event` 返回新事件序列；当前动作不会持久化 Task 状态、证据或事件。

## 依赖规则

1. 规范动作可以依赖共享领域值和它明确组合的更小动作，不得导入 `adapters/`、`dry_run.py` 或未来执行器。
2. `models.py`、`validation.py`、`scope_lock.py`、`stop_policy.py` 和 `state_machine.py` 仅为已有调用保留兼容转发；新代码不得依赖这些聚合外观。
3. 适配器只做一种外部能力转换。Manifest 适配器只读清单，Filesystem 适配器只解析最终路径；二者都不执行合同命令。
4. `dry_run.py` 可以组合多个只读动作形成报告，但其他执行组件不得把它当作领域 API。
5. 未来 Git/worktree、进程、Orca、调度和合并能力必须位于独立适配层或独立 change 中，只能调用上述动作，不得把其副作用反向放入动作模块。

状态转换决定与审计事件生成保持同一个原子动作：细分不能允许调用方取得新目标状态却没有对应事件。外部状态变更和事件持久化仍由后续适配器负责。
