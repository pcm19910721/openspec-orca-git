## 1. 合同模型与结构校验

- [x] 1.1 新建独立的 `supervised_execution` 领域包，定义 Task Contract、验证计划、预算和审计事件的版本化数据模型；用 JSON 往返、未知字段、缺失字段和非法类型单元测试验证完成，测试结果作为完成证据。
- [x] 1.2 实现无 workspace 访问的结构校验器，覆盖标识唯一性、修订递增、必填边界和已派发修订不可变；运行定向单元测试并保存字段级诊断断言作为完成证据。
- [x] 1.3 实现任务依赖图和验收场景到证据来源的完整性校验；以循环依赖、缺失依赖和无证据场景测试全部通过作为完成证据。

完成证据（2026-08-24）：`python -m unittest tests.test_supervised_execution_contract -v` 运行 12 项通过；`python -m unittest discover -s tests -v` 运行 20 项通过；领域包禁用适配器导入检查无匹配。

## 2. 任务切片与 Scope Lock 纯策略

- [x] 2.1 实现规范化可写范围的重叠分析，只返回可并行或必须串行的领域决策；以无交集、父子路径重叠、拒绝规则优先和依赖串行化测试作为完成证据。
- [x] 2.2 实现默认拒绝的 Scope Lock 策略，分别判断读取、写入、创建、删除、移动和执行授权；以绝对路径、上级跳转、最终路径越界及未声明操作均被拒绝的测试作为完成证据。
- [x] 2.3 实现受保护基线检查和更高修订扩围规则；以既有修改保留、原地扩围拒绝和 coordinator 新修订获准的测试作为完成证据。

完成证据（2026-08-24）：`python -m unittest tests.test_supervised_execution_scope_lock -v` 运行 10 项通过；覆盖无交集/父子重叠/拒绝优先/依赖串行化、六类操作、绝对路径/上级跳转/最终越界、受保护基线与 coordinator 更高修订扩围。

## 3. 验证证据与安全止损

- [x] 3.1 实现行为新增、缺陷修复、重构和非代码变更的类型化证据门禁；以红绿证据、重构前后证据、严格检查器证据及绑定修订的豁免测试作为完成证据。
- [x] 3.2 实现失败指纹和预算计数，覆盖超时、总尝试、相同失败次数和修改规模；以边界值和相同失败达到上限后返回 `PAUSED` 的测试作为完成证据。
- [x] 3.3 实现硬停止策略，覆盖 Scope Lock 违规、未授权破坏性操作、基线异常和合并冲突；以所有场景返回 `ESCALATED` 且不产生清理动作的测试作为完成证据。

完成证据（2026-08-24）：`python -m unittest tests.test_supervised_execution_verification_stop -v` 运行 8 项通过；验证四类证据门禁、当前修订 coordinator 豁免、失败指纹、预算边界与四类硬停止均保留现场且无清理动作。

## 4. 状态机与审计

- [x] 4.1 实现显式状态转换表和 actor 权限，确保 worker 完成只能进入 `VERIFYING`、coordinator 验收才能进入 `DONE`、`ABORTED` 不可恢复；以合法和非法转换参数化测试作为完成证据。
- [x] 4.2 让每个获准或拒绝的转换生成追加式审计事件，包含 actor、时间、Run、Task、修订、前后状态、原因和证据引用；以事件字段完整性和旧事件不可覆盖测试作为完成证据。
- [x] 4.3 实现 `PAUSED`、`ESCALATED` 的显式恢复判断；以缺少 coordinator 决策时拒绝、有效决策或更高修订时允许的测试作为完成证据。

完成证据（2026-08-24）：`python -m unittest tests.test_supervised_execution_state_machine -v` 运行 8 项通过；覆盖显式转换/actor 权限、worker 到 `VERIFYING`、coordinator 验收到 `DONE`、终态、获准与拒绝事件、追加不可覆盖以及两类恢复依据。

## 5. 解耦端口与只读适配

- [x] 5.1 定义 workspace 解析、最终路径解析、基线读取、证据存储和审计存储端口，并用内存测试替身证明领域包不导入 Git、Orca、asyncio 或进程执行模块；依赖检查和单元测试结果作为完成证据。
- [x] 5.2 增加只读 manifest 适配器，把 `control/projects.json` 的 workspace 和验证条目固化为合同上下文；以合法/非法清单测试及“未执行任何清单命令”的断言作为完成证据。
- [x] 5.3 提供合同 dry-run 校验入口，只输出结构诊断、依赖环和范围冲突；以运行前后 workspace 内容与代理状态不变的集成测试作为完成证据。

完成证据（2026-08-24）：`python -m unittest tests.test_supervised_execution_ports_adapters_dry_run -v` 运行 6 项通过；五类端口内存替身、核心禁用依赖、合法/非法 manifest、命令零执行、只读最终路径解析及 dry-run 前后 workspace/代理状态不变均通过。

## 6. 集成验证与文档

- [x] 6.1 为每项 `supervised-execution` Scenario 建立测试追踪矩阵，确认每个 Requirement 至少有一个自动化或明确人工验收入口；完整矩阵和无遗漏检查作为完成证据。
- [x] 6.2 更新架构、开发和运行文档，只描述已实现的合同校验入口与适配边界；以文档链接检查和实现行为对照审查作为完成证据。
- [x] 6.3 运行 `python -m unittest discover -s tests -v`、`openspec validate define-supervised-execution-contract --strict --no-interactive`、`openspec validate --all --strict --no-interactive` 和项目清单验证命令；记录实际命令、退出码与遗留限制作为完成证据。

完成证据（2026-08-24）：`python -m unittest tests.test_supervised_execution_traceability -v` 运行 3 项通过；17 个 Scenario 各有唯一自动化入口，7 个 Requirement 均已覆盖，矩阵中的测试方法全部存在，三份文档的本地链接及已实现模块/入口对照检查通过。

完成证据（2026-08-24，最终门禁）：`python -m unittest discover -s tests -v` 退出码 0，56 项通过；`openspec validate define-supervised-execution-contract --strict --no-interactive` 退出码 0；`openspec validate --all --strict --no-interactive` 退出码 0，2 项通过。`control/projects.json` 审计确认唯一 workspace validation 与上述全量 OpenSpec 命令完全相同，该次实际执行同时构成清单验证证据。遗留限制：仅实现无副作用合同内核、只读 manifest/最终路径适配器和 dry-run；未实现 worktree 管理、命令执行、并发调度、自动冲突解决、自动合并、Git/Orca 连接或任何自动清理/重置。

## 7. 细粒度动作边界重构

- [x] 7.1 将合同编解码、单合同校验、修订校验和依赖校验拆成独立动作；旧模块仅保留兼容转发。
- [x] 7.2 将路径、范围冲突、操作授权、扩围、失败指纹、预算、硬停止、恢复、状态转换和审计追加拆成独立动作，并保持状态转换与审计事件生成原子。
- [x] 7.3 增加架构边界测试，拒绝规范动作导入执行引擎依赖或兼容聚合外观；补充拒绝子树祖先删除/移动和全部治理角色的回归测试。
- [x] 7.4 更新动作目录、proposal 影响范围和 Starter 白名单，运行全量测试与 OpenSpec 严格校验并记录实际结果。

完成证据（2026-08-24，细粒度动作重构）：`python -m unittest discover -s tests -v` 退出码 0，59 项通过；`openspec validate define-supervised-execution-contract --strict --no-interactive` 退出码 0；`openspec validate --all --strict --no-interactive` 退出码 0，2 项通过；`.\tools\check-project.ps1 -Root .` 退出码 0。架构测试确认规范动作不导入 Git、Orca、`asyncio`、进程执行依赖或兼容聚合外观；旧模块仅保留兼容转发。回归测试确认删除/移动操作不能通过祖先目录连带影响拒绝子树，Manifest 只读适配器接受项目治理层声明的全部角色。

## 8. 归档前语义收紧与验收准备

- [x] 8.1 将规范中的拒绝、目标状态、停止重试和审计追加明确限定为纯决策输出，不宣称外部状态已经改变。
- [x] 8.2 增加“纯决策不等于外部状态改变”Scenario、自动化入口和文档边界回归检查。
- [x] 8.3 建立归档前验收记录，保留 coordinator 明确验收与授权门禁，不伪造归档决定。
- [x] 8.4 重跑定向测试、全量测试、change/全量 OpenSpec 严格校验和项目检查，并记录实际结果。

完成证据（2026-08-24，归档前语义收紧）：定向测试首次运行退出码 1，发现动作目录文档未纳入边界追踪；补入追踪范围后 `python -m unittest tests.test_supervised_execution_state_machine tests.test_supervised_execution_traceability -v` 退出码 0，13 项通过。`python -m unittest discover -s tests -v` 退出码 0，61 项通过；`openspec validate define-supervised-execution-contract --strict --no-interactive` 退出码 0；`openspec validate --all --strict --no-interactive` 退出码 0，2 项通过；`.\tools\check-project.ps1 -Root .` 退出码 0。`pre-archive-acceptance.md` 保持 `COORDINATOR_ACCEPTANCE_PENDING`，未执行归档、提交、remote 或推送。
