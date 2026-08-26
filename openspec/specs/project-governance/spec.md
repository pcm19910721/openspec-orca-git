# project-governance Specification

## Purpose
为不同项目提供一个可复制、可验证且默认安全的规格驱动治理基线，使单人工作与 Orca 受监督多代理协作共享同一事实源、项目映射和验收生命周期。

## Requirements

### Requirement: 应用过程默认安全且可重复
应用工具 MUST 从根目录规范文件的显式白名单复制项目骨架，MUST 支持 dry-run，MUST 默认保留内容不同的既有文件，并 SHALL 在相同参数重复运行时把相同文件报告为未变化；生成的 `AGENTS.md` MUST 与根 `AGENTS.md` 完全一致。

#### Scenario: Dry-run 预览
- **WHEN** 用户对不存在的目标目录执行 dry-run
- **THEN** 工具返回将创建的逐文件计划且不创建目标目录

#### Scenario: 遇到既有文件
- **WHEN** 目标中存在内容不同的同名文件且用户未明确允许覆盖
- **THEN** 工具报告冲突并保持该文件内容不变

#### Scenario: 重复应用
- **WHEN** 用户以相同项目名再次应用已成功生成的项目骨架
- **THEN** 工具成功结束并把所有相同文件报告为未变化

#### Scenario: 生成唯一代理规则
- **WHEN** 用户把项目骨架应用到新目录
- **THEN** 目标 AGENTS 与 Starter Repository 根 AGENTS 字节一致，且不存在第二份 AGENTS 模板

### Requirement: 多项目映射合法且可审计
系统 MUST 以声明式清单描述一个逻辑总项目及一个或多个 repository 或 folder workspace，并记录相对路径、角色、文档入口和参数数组形式的验证命令；验证清单时 MUST 拒绝绝对路径、上级跳转、重复标识和非法字段，且不得执行清单命令。

#### Scenario: 清单合法
- **WHEN** 清单包含唯一标识、合法相对路径、允许角色和参数数组命令
- **THEN** 验证入口接受该映射而不执行任何验证命令

#### Scenario: 清单路径越界
- **WHEN** workspace 路径是绝对路径或包含上级跳转
- **THEN** 验证入口返回明确错误且不修改工作区

### Requirement: 状态入口区分必需与可选工具
状态入口 SHALL 检查结构完整性、项目映射、OpenSpec 可用性和最低版本，并 MUST 运行可用项目的 OpenSpec 严格校验；Orca CLI 缺失 MUST 产生可恢复提示，Gemini CLI 缺失 MUST 被报告为允许的可选状态。

#### Scenario: 仅可选 CLI 缺失
- **WHEN** OpenSpec 和项目结构有效，但 Orca 或 Gemini CLI 未安装
- **THEN** 状态入口不执行破坏性操作，并分别给出 Orca 警告或 Gemini 允许状态

#### Scenario: OpenSpec 无效
- **WHEN** OpenSpec 不可用、版本过低或严格校验失败
- **THEN** 状态入口返回失败并包含可诊断原因

### Requirement: Orca 使用完整监督生命周期
coordinator MUST 在每次 Orca 操作前读取当前二进制的版本匹配指南，并直接使用 Orca 公共接口管理 Run、Task、Dispatch、Worker、Terminal 和 Worktree。项目工具 MUST 只负责 Task Spec/契约/OpenSpec/Git 基线 check、对精确 worker worktree 的 Scope Lock/3-5-300/测试 gate，以及 commit/OpenSpec archive/严格校验/本地安全合流 integrate；MUST NOT 包装或重复实现 Orca 等待、重试、release、资源映射或断点恢复状态。

#### Scenario: Worker 请求决定
- **WHEN** worker 对任务边界内的真实选择发送 question 或 escalation
- **THEN** coordinator 在 Orca 原生监督链路中取得真实决定，不由项目执行器猜测回答

#### Scenario: Worker 完成并验收
- **WHEN** Orca 原生 Dispatch 收到 worker_done
- **THEN** coordinator 使用完整精确 worktree ID 运行项目 gate，只有范围合法且全部验证 Exit Code 0 才允许 integrate

#### Scenario: 会话中断后恢复
- **WHEN** coordinator 在 Dispatch、release 或清理前后中断
- **THEN** 新会话查询 Orca Run/Task/Dispatch/Worker/Worktree、OpenSpec 和 Git 恢复，不读取本地 lifecycle ledger

#### Scenario: 失败任务保留现场
- **WHEN** worker、gate、归档校验或合流任一步骤失败
- **THEN** master、OpenSpec archive 状态和失败 worktree 保持不变，重试或结算只使用 Orca 原生 retry-of、stop/abandon 与 worker-release 语义

### Requirement: Gemini 仅为未来可选适配器
母版 MUST NOT 安装 Gemini CLI 或把它作为初始化、规格、测试、状态检查的必需依赖；未来适配器 MUST 保持 OpenSpec 的事实源地位并单独获得显式安装授权。

#### Scenario: 未安装 Gemini
- **WHEN** 用户在没有 Gemini CLI 的环境中应用、验证和使用母版
- **THEN** 除可选状态提示外，核心流程全部可用

### Requirement: 当前项目清单开箱可用
Starter Repository MUST 在根 `control/projects.json` 提供合法的通用项目身份、根 workspace、角色、文档入口和 OpenSpec 验证命令，并 SHALL 以 `projects.example.json` 单独展示脱敏的多 workspace 配置。

#### Scenario: 未初始化项目身份
- **WHEN** 用户刚复制 Starter Repository 且尚未修改项目名称
- **THEN** 状态入口仍接受默认 `control/projects.json` 并能定位根 workspace

### Requirement: 项目身份可以安全原地初始化
初始化入口 MUST 接受项目根、项目名和可选项目 ID，MUST 支持 dry-run，并 SHALL 只更新 README 标题、OpenSpec 项目上下文和当前项目清单中的身份字段，不得修改业务代码、执行清单命令或启动代理。

#### Scenario: 原地初始化预览
- **WHEN** 用户对复制后的项目执行初始化 dry-run
- **THEN** 工具报告三个身份文件的计划且不改变文件内容

#### Scenario: 原地初始化成功
- **WHEN** 用户确认项目名和项目 ID 并执行初始化
- **THEN** README、OpenSpec 上下文和当前项目清单使用新身份，且项目严格校验仍然通过

### Requirement: AGENTS 按任务路由事实源
根 `AGENTS.md` MUST 定义事实优先级、任务启动协议、项目路径地图、任务类型路由、OpenSpec/Orca 生命周期和完成前检查，使代理无需依赖第二份模板即可确定下一步读取与验证入口。

#### Scenario: 实现活跃变更
- **WHEN** 代理收到实现已有 OpenSpec change 的任务
- **THEN** AGENTS 指示其读取该 change 的 proposal、spec、design、tasks，确认 workspace 后实施并运行对应验证

#### Scenario: 事实互相冲突
- **WHEN** 活跃 change、正式 spec、文档或代码对行为的描述不一致且不能解释为预期增量
- **THEN** AGENTS 指示代理停止猜测并通过受监督问题或升级渠道确认

### Requirement: Starter Repository 提供单一可复用结构
系统 SHALL 使根目录本身成为可直接复制的新项目骨架，并 MUST 以根 `AGENTS.md` 作为唯一代理规则源；根目录 SHALL 提供中文入口、分类文档树、OpenSpec 配置与正式规格、有效的当前项目控制清单，且不得维护会与根规则漂移的第二份项目 AGENTS 模板。

#### Scenario: 应用到空项目
- **WHEN** 用户复制 Starter Repository 内容到一个空项目且不复制原 `.git`
- **THEN** 目标立即具有 AGENTS、docs、openspec 和有效 control 映射，并由唯一根 AGENTS 约束代理

#### Scenario: 代理开始任务
- **WHEN** 代理进入项目准备处理任务
- **THEN** 根 AGENTS 指示其识别 workspace、任务类型、相关 OpenSpec 事实、必读文档、写入边界和验证入口

### Requirement: 对话默认不构成需求或实施授权
系统 MUST 将用户对问题、体验、想法、方案和取舍的描述默认为讨论，除非用户明确表达把已讨论结论正式化的意图；讨论阶段 MUST NOT 创建或修改 OpenSpec change、Task Spec、Orca 运行资源、Worktree 或实现文件。只读分析、资料核对、复述和澄清问题不受此限制。

#### Scenario: 用户描述遇到的问题
- **WHEN** 用户描述问题、表达不满或讨论可能方案，但没有明确要求把结论正式化
- **THEN** 代理继续分析、澄清或复述，且不创建需求制品、执行资源或实现修改

#### Scenario: 用户使用试探性表达
- **WHEN** 用户使用“能不能”“要是这样”“我觉得可以讨论”等试探性表达
- **THEN** 代理不得仅凭关键词把该表达解释为正式需求或实施授权

### Requirement: 正式化前提供通俗确认单
当讨论已经足以形成候选需求时，代理 MUST 在请求正式化确认前，以适合当前用户理解的日常语言说明遇到的问题、希望得到的结果、范围内事项、范围外事项、可直接操作或观察的验收标准以及仍未确定的事项。用户可见说明 MUST 将内部工程约束与用户需要确认的产品结果分开，不得要求用户自行从 OpenSpec、Task Spec 或技术术语中推断边界和验收结果。

#### Scenario: 候选需求已经基本清楚
- **WHEN** 问题、目标和主要取舍已经足以形成候选需求
- **THEN** 代理向用户提供包含问题、目标结果、范围内、范围外、验收方式和未决事项的通俗确认单

#### Scenario: 验收标准包含内部术语
- **WHEN** 规格使用 Scenario、Gate、Exit Code、Scope Lock 或 Worktree 等内部术语描述验收
- **THEN** 代理同时给出用户能够直接操作或观察的等价说明，并把内部门禁作为独立补充信息

#### Scenario: 仍有影响范围的未决事项
- **WHEN** 一个未决选择会改变交付范围、用户可见结果或验收标准
- **THEN** 代理明确列出该事项并保持讨论状态，不得自行选择答案或声称需求已经确定

### Requirement: OpenSpec 正式化与实施使用独立确认
只有用户在看过通俗确认单后明确要求正式化，代理才 SHALL 创建或更新对应 OpenSpec change；正式化授权 MUST 仅授权需求制品工作，不授权创建实现 Task Spec、Orca 资源、Worktree 或修改实现。OpenSpec 内容完成后，代理 MUST 再以通俗语言解释最终结果、范围和验收方式；只有用户确认该 OpenSpec 准确并明确要求开始实施，且 change 已通过严格校验，才允许进入实施流程。

#### Scenario: 用户明确要求整理成 OpenSpec
- **WHEN** 用户在确认候选需求后明确要求将其整理成正式 OpenSpec
- **THEN** 代理创建或更新 OpenSpec change 并交付审阅，但不创建实现 Task Spec、Orca 资源、Worktree 或实现修改

#### Scenario: OpenSpec 等待用户审阅
- **WHEN** OpenSpec change 已完成并通过严格校验，但用户尚未确认其内容并要求实施
- **THEN** 代理用通俗语言说明将实现什么、不实现什么以及如何验收，并保持实施未启动

#### Scenario: 用户确认并要求开始实施
- **WHEN** 用户确认对应 OpenSpec 准确并明确要求开始实施，且严格校验成功
- **THEN** 代理才进入 Task Spec、契约、Orca、Worktree、TDD 和项目门禁流程

#### Scenario: 用户在 OpenSpec 审阅时改变需求
- **WHEN** 用户在审阅时修改目标、边界或验收标准
- **THEN** 代理先更新 OpenSpec、重新提供通俗说明并重新取得实施确认，不沿用旧确认直接实施
