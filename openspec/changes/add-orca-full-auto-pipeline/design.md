## Context

参见 `proposal.md`。当前 `tools/supervised_execution/` 只产生纯领域决定，明确不启动 Orca、不执行命令、不管理 worktree 或合流；当前 Task Spec 是人读 Markdown，尚无稳定机器合同。实现必须兼容 Python 3.8+、仅使用标准库，并以本机 Orca 1.4.188 公共 CLI 的版本匹配指南为命令依据。

## Goals / Non-Goals

**Goals:**

- 提供从 Task Spec 预检到 Orca 受监督 worker、独立验证和可选合流的单一 CLI。
- 所有外部副作用都有显式模式，所有验证命令使用 argv 数组且不经过 shell。
- 失败默认保留现场；输出稳定 JSON，便于操作者或 CI 审计。
- 继续执行 3-5-300、契约只读和 Scope Lock，不引入 BMAD 角色层。

**Non-Goals:**

- 不自动生成业务 OpenSpec 或替代规格评审。
- 不自动解决合并冲突、不 reset、不推送远端、不安装 Orca/Codex/Claude。
- 不保证不同 Orca 版本的私有字段；只消费公共命令的稳定语义，对缺失字段明确失败。

## Decisions

### 1. Task Spec 保持单个 Markdown，并内嵌 JSON 合同

模板增加带固定起止标记的 JSON 区块。JSON Schema 放在 `types/` 作为强类型事实源，执行器用标准库执行等价校验。这样同时满足单文件 Spec + Checklist 和无 YAML/JSON Schema 第三方依赖。替代方案是独立 manifest sidecar，但会产生双事实源和漂移。

### 2. 使用一个薄执行器直接组合 Orca 公共命令

执行器调用 `orca status --json`、`orchestration run-create`、`task-create`、`worker-start`、`check --wait`、`worker-show` 和 `worker-release`。不把旧纯决策模块扩展成第二套调度器，因为 Orca 已持有 Run/Task/Dispatch 的真实状态。命令输出必须满足统一 `{ok,result}` 信封，否则停止并保留原始诊断。

### 3. 默认 check，显式 execute/merge/cleanup

CLI 默认只预检；`--execute` 才创建 Orca 状态和 worker，`--merge` 才允许在门禁后创建任务 commit 并合流父分支，`--cleanup` 只在成功合流后删除 Orca worktree。`--merge` 蕴含执行但不蕴含远端 push。相比单一“全权限”开关，这能让 CI 和人工采用同一入口而不意外写入。

### 4. 顺序拓扑执行作为第一版确定性策略

执行器校验依赖无环并按稳定拓扑顺序一次派发一个 Task。每个 worker 使用 `new-child` 和 `--setup run`。这牺牲并发吞吐，但避免范围不重叠判定与多分支合流竞态；后续可在不改变 Task Spec 合同的情况下增加并行 wave。

### 5. worker_done 只是进入 coordinator 门禁的信号

执行器从 Orca Delivery 接受与当前 Task/Dispatch 匹配的 `worker_done`，随后在 worker worktree 独立读取 `git status` 和 diff、执行每条验证 argv。自报文件和测试摘要只保存为审计信息，不参与通过判定。question/escalation 不能自动猜测答案：保存诊断并停止该尝试。

### 6. 合流使用任务级 commit，失败不做破坏性恢复

只有 `--merge` 且门禁通过时，执行器在 worker worktree 仅暂存 Allowed Files，创建任务 commit，再在干净父工作区执行非快进合流。任何失败都不 reset、不删除 worktree；最多 3 次尝试由 Orca retry dispatch 表达。自动清理仅在合流成功且显式 `--cleanup` 时发生。

## Risks / Trade-offs

- [Orca JSON 字段随版本变化] → 只读取公共信封并对必要 ID/path 缺失给出明确错误；以真实 CLI 集成预检覆盖当前版本。
- [worker 长时间无消息] → 使用有界 `check --wait`，超时作为可恢复失败，不把静默误判为完成。
- [验证命令具有项目副作用] → 仅接受参数数组、禁止 shell，并在隔离 worktree 中执行；命令仍须由 Task Spec 和项目规则审计。
- [自动 commit/merge 影响历史] → 默认关闭，要求 `--merge`；冲突保留现场且不 reset。
- [当前无首个 commit] → 执行预检硬失败；操作者建立基线前仍可完成合同校验和单元测试。

## Migration Plan

1. 增加合同、模板解析和定向测试，保持旧纯决策模块可用。
2. 增加 Orca 执行与独立门禁，并以 fake CLI 测试命令和失败语义。
3. 更新运行入口；用真实 Orca 运行只读状态预检。
4. 操作者审查当前全部未跟踪文件并自行建立首个基线 commit 后，才可执行真实 worker 流程。
5. 稳定后另建变更决定是否删除旧纯决策模块；本变更不做破坏性迁移。
