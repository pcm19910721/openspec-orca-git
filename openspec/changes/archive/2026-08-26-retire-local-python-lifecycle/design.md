## Context

当前正式 `orca-automation` 与 `project-governance` spec 已声明 Orca 是运行态唯一事实源，项目 Python 只做确定性门禁。仓库仍同时存在两类实现：

- `tools/orca_automation/`：读取 Task Spec，检查基线、范围、diff、验证 argv，并完成受限 Git/OpenSpec 本地合流；这是要保留的门禁。
- `tools/supervised_execution/`：定义 Run/Task 状态、attempt 和失败预算、恢复、状态转换、审计事件及 dry-run；即使当前大部分函数无副作用，它仍是一套项目侧生命周期模型和可执行入口，应退役。

图索引 generation `2026-08-23T15:41:43Z` 将 `tools/` 与 `docs/` 排除在索引外，因此本变更的影响结论以对排除范围的逐文件读取和 `rg` 审计为准；不能把图查询零命中解释为不存在实现。

## Goals / Non-Goals

**Goals:**

- 物理移除项目侧 Run/Task 状态机、attempt/恢复/审计模型和 dry-run 入口。
- 删除只验证上述本地状态机的测试，同时保留并加强 Orca 原生边界测试。
- 保留 `tools.orca_automation` 的合同、preflight、gate、process client 和 integrate 实现。
- 让现行文档与模板只暴露 Orca 原生命令 + 项目 check/gate/integrate。

**Non-Goals:**

- 不修改 Orca 本体或执行任何 Orca 操作。
- 不重写、复活或兼容旧 pipeline。
- 不清理历史归档中的审计记录，不追求历史字符串清零。
- 不改变 `types/` 契约，不增加新的 coordinator Skill。

## Decisions

### 1. 按物理能力而不是副作用强弱判断旧实现

本地状态机即使只返回不可变决定，仍定义 `DISPATCHED/RUNNING/PAUSED/DONE`、attempt 上限和恢复授权，并为未来适配器保留执行接口。这与 Orca 原生资源作为唯一运行态事实源冲突，因此整包删除，不保留“只读兼容层”。

### 2. 确定性门禁按调用边界保留

`tools.orca_automation` 可以执行 Task Spec 明示的验证 argv、Git 和 OpenSpec 命令，但不得调用 `orca`，不得保存资源映射或 ledger，也不得提供 wait/retry/release/cleanup 子命令。CLI 子命令集合固定为 `check`、`gate`、`integrate`。

### 3. 用仓库边界测试驱动退役

先扩展并重命名原生边界测试，使其检查：旧 package/`pipeline.py` 不存在；`tools.orca_automation` 无生命周期令牌；CLI 只有三个确定性命令；现行操作文档声明无旧回退。该测试在删除前必须失败，删除与文档更新后必须通过。

### 4. 活跃冲突规格删除，历史归档不改

`define-supervised-execution-contract` 从未归档为正式能力，且当前目标明确否决其本地状态模型，所以删除该活跃 change，而不调用 `openspec archive` 把冲突行为合入正式 spec。已在 Git 与既有 archive 中形成的历史审计材料不改写。

### 5. 以小 Task Specs 顺序删除

每个实现 Task Spec 把自身和最多两个目标文件列入 Allowed Files；每批删除与 Task Spec 合计不超过 300 行。顺序为边界 RED、实现删除、专用测试删除、文档/模板收口、活跃冲突 change 删除、边界 GREEN 与全量验证。

## Risks / Trade-offs

- [大量小文件导致任务数量增加] → 按 3-5-300 强制拆分，使用明确依赖序列和逐批存在性验证。
- [误删仍有价值的确定性规则] → `tools.orca_automation`、Task Spec schema、正式 Orca specs 和项目模板基础验证均保留并跑回归。
- [历史材料仍出现 pipeline 字符串] → 最终审计区分现行范围与 archive；历史只作为审计事实，不作为入口。

## Migration Plan

1. 严格校验本 change，并机器校验全部 Task Spec 合同与 Scope Lock。
2. 扩展边界测试并取得预期 RED。
3. 按 Task Spec 顺序删除本地生命周期实现与专用测试。
4. 更新现行文档、模板白名单和冲突活跃 change。
5. 取得边界 GREEN，执行每个 Task Spec 验证、两条控制面全量验证与最终引用审计。
6. 将本 change 归档进正式 `orca-automation` spec；不提交或推送。
