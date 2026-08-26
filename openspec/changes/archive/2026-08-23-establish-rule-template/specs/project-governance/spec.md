## Purpose

为不同项目提供一个可复制、可验证且默认安全的规格驱动治理基线，使单人工作与 Orca 受监督多代理协作共享同一事实源、项目映射和验收生命周期。

## ADDED Requirements

### Requirement: 母版提供完整可复用结构
系统 SHALL 提供根代理规则、中文使用说明、分类文档树、OpenSpec 配置与正式规格模板，以及声明式项目控制面模板，且不得把任何具体业务仓库设为隐式总项目。

#### Scenario: 应用到空项目
- **WHEN** 用户把母版应用到一个空目标目录
- **THEN** 目标获得 AGENTS、docs、openspec 和 control 的标准结构，且项目名由参数渲染

### Requirement: 应用过程默认安全且可重复
应用工具 MUST 支持 dry-run，MUST 默认保留内容不同的既有文件，并 SHALL 在相同参数重复运行时把相同文件报告为未变化。

#### Scenario: Dry-run 预览
- **WHEN** 用户对不存在的目标目录执行 dry-run
- **THEN** 工具返回将创建的逐文件计划且不创建目标目录

#### Scenario: 遇到既有文件
- **WHEN** 目标中存在内容不同的同名文件且用户未明确允许覆盖
- **THEN** 工具报告冲突并保持该文件内容不变

#### Scenario: 重复应用
- **WHEN** 用户以相同项目名再次应用已成功生成的母版
- **THEN** 工具成功结束并把所有相同文件报告为未变化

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
coordinator MUST 创建 Run 和有界 Task、按已校验清单派发到正确 workspace、监听 question、escalation 与 worker_done、对照规格和验证证据验收，并在归档后释放 worker；系统 MUST NOT 因读取规则或清单而自行启动无限代理。

#### Scenario: Worker 请求决定
- **WHEN** worker 对任务边界内的真实选择发送 question
- **THEN** coordinator 依据规格回答并保留在同一 Run 的监督链路中

#### Scenario: Worker 完成并验收
- **WHEN** worker_done 包含修改、实际验证结果和遗留限制
- **THEN** coordinator 对照规格场景验收，只有通过后才归档变更并释放 worker

### Requirement: Gemini 仅为未来可选适配器
母版 MUST NOT 安装 Gemini CLI 或把它作为初始化、规格、测试、状态检查的必需依赖；未来适配器 MUST 保持 OpenSpec 的事实源地位并单独获得显式安装授权。

#### Scenario: 未安装 Gemini
- **WHEN** 用户在没有 Gemini CLI 的环境中应用、验证和使用母版
- **THEN** 除可选状态提示外，核心流程全部可用
