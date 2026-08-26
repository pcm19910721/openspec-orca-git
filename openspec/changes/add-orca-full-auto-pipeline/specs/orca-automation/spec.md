## Purpose

为轻量规格驱动开发提供可实际运行的 Orca 自动执行入口，使有界 Task Spec 能在隔离 worktree 中由受监督 worker 实施，并由 coordinator 独立验证后受控合流。

## ADDED Requirements

### Requirement: Task Spec 可被机器校验
系统 MUST 从单个 Task Spec 读取任务标识、目标、OpenSpec change、workspace、worker、契约引用、依赖、Scope Lock、3~5 项 Checklist 和参数数组形式的验证命令；MUST 拒绝缺少字段、路径不精确、允许文件超过 3 个、契约可写、依赖不存在或命令使用 shell 字符串的任务。

#### Scenario: 合法 Task Spec
- **WHEN** Task Spec 包含完整机器合同、1~3 个精确允许文件、3~5 项 Checklist 和至少一个参数数组验证命令
- **THEN** 预检接受该任务且不启动 worker、不修改 Git 或 Orca 状态

#### Scenario: Task Spec 越界
- **WHEN** Task Spec 允许目录、通配符、绝对路径、上级跳转、`types/` 契约写入或超过 3 个文件
- **THEN** 预检返回可定位诊断和非零退出码且不创建 Run

### Requirement: 执行前置条件真实可验证
执行入口 MUST 验证 Orca runtime 可达、项目 workspace 与清单一致、Git 存在非空基线提交且父工作区干净；任一前置条件失败时 MUST 在任何 Run、Task、worker、commit、merge 或 cleanup 副作用之前停止。

#### Scenario: 仓库没有基线提交
- **WHEN** 操作者对没有首个 commit 的仓库请求执行
- **THEN** 系统返回明确的 Git 基线诊断且不创建 Orca Run 或 worker

#### Scenario: 仅执行预检
- **WHEN** 操作者未提供显式执行选项
- **THEN** 系统只校验合同、本机工具和仓库条件，并输出不会发生外部副作用的结果

### Requirement: Orca 生命周期使用公共编排接口
执行入口 MUST 通过当前 Orca CLI 的 Run、Task、受监督 worker、消息等待、worker 状态和释放接口完成生命周期；每个实现任务 MUST 使用独立的新子 worktree，依赖任务 MUST 按拓扑顺序派发，且 worker_done 只触发验证阶段而不得直接代表完成。

#### Scenario: 派发有依赖任务
- **WHEN** 两个合法 Task Spec 声明后者依赖前者
- **THEN** 系统先完成并验收前者，再为后者创建 Orca Task 和隔离 worker

#### Scenario: Worker 自报成功
- **WHEN** worker 发送成功的 worker_done
- **THEN** 系统进入独立验证而不是直接把任务标记为合流完成

#### Scenario: Worker 启动回执失败但已有副作用
- **WHEN** `worker-start` 返回非零但结构化回执或随后可见的 Run/Task 状态证明已经创建唯一 Dispatch
- **THEN** 系统保留完整结构化诊断、接管该 Dispatch 并继续其实际状态，不得重复启动 worker；无法唯一确认时停止并保留现场

### Requirement: 独立门禁约束范围和验证
coordinator MUST 在 worker worktree 中独立读取 Git 状态，确认所有修改都在 Allowed Files、实际修改不超过 3 个文件和 300 行，并逐条以参数数组直接执行验证命令；只有范围门禁和全部命令 Exit Code 0 时任务才可提交或合流。

#### Scenario: 修改未授权文件
- **WHEN** worker_done 后 Git 状态包含任何未列入 Allowed Files 的路径
- **THEN** 系统拒绝提交与合流、保留现场并返回越界路径

#### Scenario: 验证命令失败
- **WHEN** 任一独立验证命令返回非零退出码
- **THEN** 系统拒绝提交与合流并记录命令、退出码和有界输出

### Requirement: 合流与清理需要显式授权且失败保留现场
系统 MUST 将执行、提交合流和成功后 worktree 清理设为分别可见的显式授权；未授权时不得实施对应副作用。失败尝试 MUST 保留 worktree 和诊断，MUST NOT 自动 reset、强制删除或推送远端；同一 Task 最多允许 3 次受监督尝试。

#### Scenario: 验收通过但未授权合流
- **WHEN** worker 修改通过全部独立门禁但操作者未授权提交合流
- **THEN** 系统报告可合流状态并保留 worktree，不创建 commit、不修改父分支

#### Scenario: 第三次尝试失败
- **WHEN** 同一 Task 的第三次受监督尝试仍失败
- **THEN** 系统停止重试、保留最后现场和全部诊断，不执行 reset、worktree 删除或远端推送

#### Scenario: 合流存在冲突
- **WHEN** 已验证 worker commit 与父分支无法干净合流
- **THEN** 系统在修改父工作区前拒绝合流、保持父分支和工作树不变并保留 worker worktree
