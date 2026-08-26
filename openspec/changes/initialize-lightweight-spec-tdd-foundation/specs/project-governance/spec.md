## ADDED Requirements

### Requirement: 轻量 Spec/TDD 目录开箱可用
Starter Repository MUST 在根目录提供 `specs/templates/`、`specs/active/`、`specs/archive/` 和 `types/`；任务模板 MUST 包含任务目标、契约引用、Scope Lock 允许/禁止清单、3~5 项 Checklist 与自动化验证命令；共享类型目录 MUST 提供可复用的强类型 API 契约示例。

#### Scenario: 初始化轻量开发底座
- **WHEN** 操作者检查 Starter Repository 根目录
- **THEN** 三个规格目录、任务模板和共享类型契约示例均存在且可直接复制使用

### Requirement: 契约先行并锁定任务范围
开发任务 MUST 在实现前引用 `types/` 下的强类型契约；普通子任务 MUST 把已引用契约视为只读。每个子任务 MUST 明确允许和禁止修改的文件，MUST NOT 修改白名单之外的路径，且单个 Checklist MUST 只有 3~5 项、单次任务修改 MUST NOT 超过 300 行或 3 个文件；超限工作 MUST 先拆分为新的子任务。

#### Scenario: 子任务请求越界修改
- **WHEN** 子任务需要修改未列入允许清单的文件，或预计超过 300 行、3 个文件
- **THEN** 执行者停止当前修改并先拆分或修订规格，不直接扩大范围

#### Scenario: 子任务尝试修改契约
- **WHEN** 普通实现子任务需要改变已引用的 `types/` 契约
- **THEN** 执行者拒绝在当前子任务内修改契约，并要求先建立独立的契约变更任务

### Requirement: 自动化测试是唯一完成门禁
行为新增和缺陷修复任务 MUST 先获得目标测试的失败结果，再以最小实现获得同一测试 Exit Code 0；只有 Checklist 声明的自动化验证全部返回 Exit Code 0 时任务才能标记完成，口头说明、日志摘要或人工声称通过 MUST NOT 替代退出码证据。

#### Scenario: 验证命令非零退出
- **WHEN** 任一 Checklist 自动化验证命令返回非零退出码
- **THEN** 子任务保持未完成状态并记录失败命令，不得口头验收

### Requirement: 重复失败触发安全硬止损
同一失败连续两轮后 MUST 预警，第三轮仍失败时 MUST 立即停止继续修改并开启干净 Session 重新分析。Git reset 只允许在任务位于隔离分支或 worktree、存在明确任务检查点且操作者显式授权时执行；系统 MUST NOT reset 共享工作区、无关修改或未经确认的未提交内容。

#### Scenario: 第三轮仍然失败
- **WHEN** 同一失败在第三轮修改后仍然复现
- **THEN** 执行者停止当前 Session、保留诊断证据，并仅在满足隔离检查点与显式授权条件时回滚任务修改

## MODIFIED Requirements

### Requirement: AGENTS 按任务路由事实源
根 `AGENTS.md` MUST 作为唯一协作宪法，定义 OpenSpec 事实优先级、契约先行、3-5-300 量化拆分、Scope Lock、TDD Exit Code 0 验收、安全硬止损和完成检查，使执行者无需角色扮演或第二套规则即可确定允许范围与验证入口。

#### Scenario: 实现活跃变更
- **WHEN** 执行者收到实现已有 OpenSpec change 的任务
- **THEN** 根 AGENTS 指示其读取该 change 的规格与 Checklist、确认契约和文件边界后实施，并运行对应自动化验证

#### Scenario: 开始实现子任务
- **WHEN** 执行者准备修改实现或测试
- **THEN** 根 AGENTS 指示其先读取活跃规格与契约、确认文件白名单、建立 3~5 项 Checklist，并从失败测试开始

#### Scenario: 事实互相冲突
- **WHEN** 用户任务、活跃规格、正式规格、契约或代码之间出现无法解释的冲突
- **THEN** 根 AGENTS 指示执行者停止猜测、保留现场并请求明确决定
