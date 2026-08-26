## MODIFIED Requirements

### Requirement: 母版提供完整可复用结构
系统 SHALL 使根目录本身成为可直接复制的新项目骨架，并 MUST 以根 `AGENTS.md` 作为唯一代理规则源；根目录 SHALL 提供中文入口、分类文档树、OpenSpec 配置与正式规格、有效的当前项目控制清单，且不得维护会与根规则漂移的第二份项目 AGENTS 模板。

#### Scenario: 应用到空项目
- **WHEN** 用户复制 Starter Repository 内容到一个空项目且不复制原 `.git`
- **THEN** 目标立即具有 AGENTS、docs、openspec 和有效 control 映射，并由唯一根 AGENTS 约束代理

#### Scenario: 代理开始任务
- **WHEN** 代理进入项目准备处理任务
- **THEN** 根 AGENTS 指示其识别 workspace、任务类型、相关 OpenSpec 事实、必读文档、写入边界和验证入口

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

## ADDED Requirements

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
