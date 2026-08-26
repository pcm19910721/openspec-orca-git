# Orca 原生受监督生命周期

## 事实源边界

- OpenSpec 定义需求和可观察行为；Task Spec/`types/` 定义本任务的强类型合同与 Scope Lock。
- Orca 独占 Run、Task、Dispatch、Worker、Terminal、Worktree 的身份、状态、retry、release 和资源恢复。
- 项目 `check`、`gate`、`integrate` 只负责确定性合同/基线、范围/测试和 Git/OpenSpec 合流门禁。
- 项目不提供旧 pipeline 回退；生命周期恢复只能查询 Orca 原生资源、OpenSpec 与 Git。
- Git 是 commit/merge 状态事实源。本地命令回执可保存为只读审计证据，但不得形成能驱动流程的 ledger。

## 启动与派发

每次操作前先运行 `orca skills get orca-cli`；涉及结构化协调时再运行 `orca skills get orchestration`。coordinator 严格复制 JSON 回执中的完整 Run、Task、Dispatch、Worker 和 `<repoId>::<worktreePath>` ID，不缩写、不从标题或路径猜测。

先严格校验 OpenSpec 与 Task Spec，运行项目 `check`。随后由 coordinator 直接创建 Run 和有界 Task，并使用 `worker-start --worktree new-child --setup run` 启动受监督 worker。项目 Python 不创建或等待这些资源。

## 监听与验收

coordinator 使用 Orca `check --wait` 接收 question、escalation 与 worker_done，并可用 `worker-show`/`worker-read` 检查精确 Dispatch。question/escalation 必须取得真实决定；超时、心跳、终端 idle 或文件出现都不代表完成。

worker_done 只允许进入项目 `gate`。coordinator 把 Orca 返回的精确 worktree 路径交给 gate，独立核对 Scope Lock、最多 3 文件/300 行并逐条执行验证 argv；任何非零 Exit Code 都拒绝 integrate。

## 合流、释放与清理

gate 通过后，项目 `integrate` 创建任务 commit、归档 OpenSpec change、运行全量严格校验并在冲突预检后本地合流 master。成功合流后 coordinator 对精确 Dispatch 执行 `worker-release`，处理 Delivery 并 ack，最后以完整 worktree ID 运行 `orca worktree rm`。

`terminal close` 不能替代受监督 Worker 的 release。失败时不得改 master、归档或删 worktree；即使已正常释放失败 worker 的终端，其 worktree 仍须保留供诊断和重试。

## 断点恢复

新会话先重新读取版本指南，再查询 `run-show`、`task-list`、`dispatch-show`、`worker-show`/`worker-list` 与 `worktree show/list`。下一动作只由这些 Orca 原生资源、OpenSpec 与 Git 决定，不读取 Python pipeline 状态、attempt 计数或终端映射。

普通重试使用 `worker-start --retry-of <dispatch_id>`；`outcome_unknown` 使用 Orca `worker-stop` 后复查，或明确 `worker-abandon` 并接受资源可能仍存活。`release_pending`/`release_unknown` 必须执行回执给出的恢复动作，不得关闭 terminal 冒充成功。

具体命令顺序见 [orca-automation.md](orca-automation.md)。
