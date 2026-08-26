## Context

Orca 1.4.188 已原生持有 Run、Task、Dispatch、Worker、Terminal 和 Worktree。项目现有 `pipeline.py` 又维护一次启动结算、消息解析、等待、attempt、release 和恢复，形成两个会分歧的状态机。首次真实 worker 已成功完成而 pipeline 重复启动的事故，是迁移到单一运行态事实源的直接依据。OpenSpec/Task Spec、强类型合同、Scope Lock、3-5-300、测试退出码和 Git 状态仍由项目负责。

## Goals / Non-Goals

**Goals:**

- coordinator 依据版本匹配的 Orca CLI 指南直接操作原生资源。
- 项目代码只提供确定性、可独立重复的 `check`、`gate` 与 `integrate`。
- 成功与失败路径都使用完整精确 Orca ID，并可由新会话查询原生资源恢复。
- 失败不修改 master、不归档、不删除 worktree；合流前保持父工作区不变。

**Non-Goals:**

- 不在 Python 中包装、隐藏或重建 Orca 生命周期。
- 不持久化 attempt、Dispatch/Terminal 映射、worker 等待状态或可驱动后续动作的 ledger。
- 不自动回答 question/escalation，不解决合并冲突，不 reset、push、修改 remote 或安装可选依赖。

## Decisions

### 1. Orca 是运行态唯一事实源

Run/Task/Dispatch/Worker/Terminal/Worktree 的身份和状态，以及 retry-of、release、stop/abandon 和资源恢复全部由 Orca 决定。coordinator 复制公共命令返回的完整 ID；项目代码不得缩短 ID、递归猜测回执或缓存可反向控制流程的映射。本地输出只能作为只读审计证据。

### 2. 项目 CLI 只保留三个确定性阶段

`check` 读取 Task Spec 合同、OpenSpec、workspace 清单和 Git 基线；`gate` 接收 Orca 返回的精确 worktree 路径，核对 Scope Lock、3 文件/300 行并逐条执行验证 argv；`integrate` 在门禁证据有效时创建任务 commit、归档 OpenSpec、严格校验并以无工作树冲突预检完成本地合流。三者都不创建、等待、重试、释放或删除 Orca 资源。

### 3. coordinator 指南直接编排公共命令

每个会话先运行 `orca skills get orca-cli`；需要 Run/Task/Dispatch 的结构化协调时再读取匹配版本的 orchestration 指南。coordinator 直接执行 Run/Task 创建、`worker-start --worktree new-child`、check/show/read、worker-release 和 `orca worktree rm`，而不是调用项目 Python 状态机。

### 4. 成功链路有明确的跨事实源顺序

先严格校验 OpenSpec 与 Task Spec，再由 Orca 创建并派发资源。`worker_done` 只允许进入项目 gate。gate 全部 Exit Code 0 后才允许 commit；随后归档 change、严格 `validate --all`、安全合流 master。成功合流后执行受监督 `worker-release`，最后用 Orca 返回的完整 worktree ID 精确清理。

### 5. 失败恢复不依赖本地运行记录

普通失败使用 Orca retry-of 创建新的原生尝试；`outcome_unknown` 查询 Dispatch/Worker 后使用 Orca 原生 stop/abandon 恢复。`release_pending` 或 `release_unknown` 依据 worker-release 回执和 worker-show 继续结算，terminal close 不替代 release。任一失败都保留 worktree，且不得修改 master、归档或清理。

### 6. 合流保持事务边界

`integrate` 在修改父工作区前锁定父 HEAD、验证父工作区干净并用 `merge-tree --write-tree` 预检冲突。合流后验证 merge commit 父节点与干净状态。冲突或校验失败时不自动恢复或删除现场。

## Risks / Trade-offs

- [CLI 随版本变化] → 每次操作前读取当前二进制的技能指南，只使用公共命令与完整回执。
- [coordinator 步骤不再由单一 Python 命令包办] → 用小型 coordinator 操作指南固定顺序，但不保存运行状态。
- [跨阶段中断] → 新会话查询 Orca 原生资源、OpenSpec、Git 和精确 worktree 后恢复，不读取本地 pipeline ledger。
- [真实验收可能留下资源] → 失败资源按设计保留并报告完整 ID，只有成功链路才 release 和精确清理。

## Migration Plan

1. 先严格校验本 change 的原生生命周期规格。
2. 更新根规则、控制清单与 operations 指南，移除 Python 生命周期入口。
3. 抽离 `check/gate/integrate`，保留合同、门禁、前置检查和安全合流逻辑。
4. 删除 pipeline 生命周期、client 生命周期语义及相应 fake lifecycle 测试。
5. 用真实 Orca 原生命令完成成功链路与受控失败链路，并记录命令、退出码和完整资源 ID。
