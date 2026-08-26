## Purpose

为受监督的单任务执行提供与调度器、worktree 和代理实现解耦的纯决策行为契约。当前能力的可观察输出限于不可变合同、诊断、授权/验证/停止/恢复/转换决策和审计事件；它不承诺外部执行器已经冻结写入、停止进程、持久化状态或事件、管理 worktree 或控制代理。

## ADDED Requirements

### Requirement: Task Contract 完整且可修订
系统 MUST 以带版本的 Task Contract 描述受监督任务；合同 MUST 包含 schema 版本、Run ID、Task ID、修订号、OpenSpec change ID、workspace ID、单一目标、非目标、依赖、允许路径、拒绝路径、允许操作、验收场景、验证计划、执行预算和完成证据要求。系统 MUST 拒绝缺少必填字段、标识重复、修订号倒退、字段类型非法或引用不存在 workspace 的合同；已派发修订 MUST 保持不可变，任何范围、验证或预算变化 MUST 产生更高修订并由 coordinator 明确发布。

#### Scenario: 缺少执行边界
- **WHEN** Task Contract 缺少 workspace、允许路径、允许操作、验证计划或执行预算中的任一必填边界
- **THEN** 系统拒绝把该合同标记为可派发，并返回可定位到字段的诊断

#### Scenario: 修改已派发合同
- **WHEN** 已派发 Task 的目标、范围、验证或预算需要改变
- **THEN** 系统保留原修订，要求 coordinator 发布更高修订，并把新旧修订关联到同一 Task ID

### Requirement: 任务切片有界且依赖可判定
每个 Task MUST 只属于一个 workspace、只有一个主要目标，并 SHALL 映射至少一个可独立判定的验收场景。任务依赖 MUST 构成无环图；准备并行执行的 Task 在规范化可写路径上 MUST NOT 重叠，除非通过依赖关系明确串行化。每个验收场景 MUST 能映射到验证计划中的证据来源。

#### Scenario: 依赖形成环
- **WHEN** 一组 Task 的依赖关系形成直接或间接循环
- **THEN** 系统拒绝把该任务组标记为可调度，并报告形成循环的 Task ID 链路

#### Scenario: 并行写入范围冲突
- **WHEN** 两个没有先后依赖的 Task 声明了重叠的可写路径
- **THEN** 系统拒绝同时派发它们，并报告冲突路径和相关 Task ID

#### Scenario: 验收场景无证据来源
- **WHEN** Task 的验收场景没有对应验证命令、检查器或人工验收证据
- **THEN** 系统拒绝把该 Task 标记为可派发

### Requirement: Scope Lock 默认拒绝越界操作
Scope Lock 预检 MUST 以已解析的 workspace 根、受保护基线、允许路径、拒绝路径、允许操作和最终路径作为不可变输入。授权动作 MUST 对绝对路径、上级跳转、经链接解析后越界的路径以及未明确允许的写入、删除、移动或执行请求返回拒绝决定。Task MUST NOT 通过当前修订获得扩大范围的决定；扩围动作只有在 coordinator 授权更高合同修订时才能返回允许。允许或拒绝决定本身 MUST NOT 执行目标操作。

#### Scenario: 规范化路径越界
- **WHEN** Task 请求写入的路径包含上级跳转，或链接解析后的最终路径位于 workspace 之外
- **THEN** 授权动作返回包含违规路径的拒绝决定，且不执行目标操作

#### Scenario: 触碰受保护基线
- **WHEN** Task 将覆盖、移动或删除派发前已存在且未被合同明确授权修改的内容
- **THEN** 授权动作返回拒绝决定并把受保护路径加入决定证据

#### Scenario: 请求扩大范围
- **WHEN** worker 发现完成目标需要修改 Scope Lock 之外的路径
- **THEN** 扩围动作拒绝当前修订，并只在 coordinator 发布更高合同修订后返回允许

### Requirement: 验证门禁按任务类型要求证据
Task Contract MUST 声明行为新增、缺陷修复、重构或非代码变更之一的验证类型。行为新增和缺陷修复 MUST 在实现证据之前提供与目标场景对应的失败证据，并在完成时提供相同场景的通过证据；重构 MUST 提供变更前和变更后通过证据；非代码变更 MUST 提供适用的严格检查器或明确人工验收证据。缺少所需证据时验证动作 MUST 返回不接受决定。任何证据豁免 MUST 由 coordinator 在当前合同修订中记录适用场景和理由；决定本身 MUST NOT 执行验证命令或持久化验收状态。

#### Scenario: 缺陷修复没有失败证据
- **WHEN** 缺陷修复 Task 只提交实现后的通过结果，且当前修订没有 coordinator 豁免
- **THEN** 验证动作返回不接受决定并指出缺少对应回归场景的失败证据

#### Scenario: 非代码变更使用严格检查
- **WHEN** 非代码 Task 的验证计划声明了适用检查器且提交结果与预期退出状态一致
- **THEN** 验证动作返回接受决定，而不要求代码测试的红灯阶段

### Requirement: 安全止损区分违规与预算耗尽
停止策略 MUST 把 Scope Lock 违规、未授权破坏性操作、受保护基线意外变化和合并冲突分类为硬停止原因，并 MUST 把超时、尝试次数耗尽、同一失败重复、修改规模超限和依赖未满足分类为预算停止原因。硬停止决定 MUST 以 `ESCALATED` 为目标状态，预算停止决定 MUST 以 `PAUSED` 为目标状态；两者 MUST 返回 `retry_allowed=False`、`preserve_workspace=True` 和结构化停止证据，硬停止决定还 MUST NOT 产生清理动作。停止决定本身 MUST NOT 冻结外部写入、停止进程、执行重试、改变持久化状态或清理现场。恢复动作只有在 coordinator 的显式决定或更高合同修订存在时才能返回允许，且对 `ABORTED` MUST 返回拒绝。

#### Scenario: 重复失败达到预算
- **WHEN** 预算动作收到同一失败指纹已达到合同声明重复上限的使用量快照
- **THEN** 动作返回以 `PAUSED` 为目标状态、禁止重试并包含失败指纹与已用预算的决定

#### Scenario: 发生硬停止
- **WHEN** 硬停止动作收到未授权破坏性操作原因
- **THEN** 动作返回以 `ESCALATED` 为目标状态、保留现场且清理动作为空的决定

#### Scenario: coordinator 恢复任务
- **WHEN** 恢复动作收到 coordinator 针对 `PAUSED` 或 `ESCALATED` 的有效决定引用或更高合同修订
- **THEN** 动作返回允许决定并包含恢复依据；它不自行重新启动外部执行流程

### Requirement: 状态转换和审计证据可追踪
Task 状态 MUST 限定为 `DRAFT`、`READY`、`DISPATCHED`、`RUNNING`、`VERIFYING`、`PAUSED`、`ESCALATED`、`DONE` 或 `ABORTED`。转换动作只有在合同校验通过时才能对 `DRAFT → READY` 返回接受；worker 完成回报最多获得 `VERIFYING` 目标状态；只有 coordinator 对照验收场景接受证据后才能获得 `DONE` 目标状态。每次获准或拒绝的转换 MUST 同时返回不可覆盖语义的审计事件，至少记录 actor、时间、Run ID、Task ID、合同修订、前后状态、原因和相关证据引用。纯追加动作 MUST 返回包含新事件的新不可变序列，但转换和追加动作 MUST NOT 持久化 Task 状态或审计事件。

#### Scenario: worker 回报完成
- **WHEN** worker 提交完成回报和验证证据
- **THEN** 转换动作返回接受的 `VERIFYING` 目标状态，而不接受直接进入 `DONE`

#### Scenario: coordinator 验收通过
- **WHEN** coordinator 确认当前合同修订的全部验收场景和完成证据均通过
- **THEN** 转换动作返回接受的 `DONE` 目标状态和包含验收依据的审计事件

#### Scenario: 非法状态转换
- **WHEN** actor 请求不满足前置条件或不属于状态模型的转换
- **THEN** 转换动作返回拒绝决定、原状态和包含拒绝原因的审计事件

### Requirement: 领域动作不冒充外部执行
读取、解析、结构校验、依赖分析、Scope Lock 预检、验证判断、停止判断、恢复判断、状态转换和审计追加 MUST 只返回不可变领域输出。它们 MUST NOT 启动代理、执行合同命令、冻结外部写入或重试、持久化 Task/证据/事件、创建或删除 worktree、修改 workspace、解决冲突或合并分支。`PAUSED`、`ESCALATED`、`DONE` 等返回状态只表示目标状态决策，Audit Event 只表示待持久化证据。任何外部执行或持久化 MUST 由后续独立适配器在有效 Task 状态和 coordinator 授权下实现。

#### Scenario: 仅校验合同
- **WHEN** 操作者请求校验一个或一组 Task Contract
- **THEN** 系统只返回校验与冲突分析结果，不执行合同中的命令且不改变 workspace 或代理状态

#### Scenario: 纯决策不等于外部状态改变
- **WHEN** 调用方请求状态转换或停止判断
- **THEN** 动作返回目标状态、停止指令或审计事件，同时保持输入与外部存储不变且不执行任何外部动作
