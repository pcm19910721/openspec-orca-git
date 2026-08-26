## ADDED Requirements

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
