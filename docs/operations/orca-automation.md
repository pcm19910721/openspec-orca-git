# Orca 原生 coordinator 操作指南

本指南只编排 Orca 1.4.188 公共命令和项目确定性门禁，不保存运行状态。项目不提供旧 pipeline 回退；命令实际执行前必须重新读取当前二进制指南，若指南与本文不同，以当前指南为准。

## 1. 规格与项目前置检查

确认父工作区有 Git HEAD 且干净，Task Spec 已严格限定 1~3 个精确文件、3~5 项 Checklist 和验证 argv：

```powershell
orca skills get orca-cli
orca skills get orchestration
openspec validate <change-id> --strict --no-interactive
python -m tools.orca_automation check specs/active/<task>.md
```

`check` 不读取或写入 Orca Run/Task/Dispatch；它只检查合同、OpenSpec、workspace 清单和 Git 基线。

## 2. 创建 Orca 原生资源

```powershell
orca status --json
orca orchestration run-create --objective "<objective>" --json
orca orchestration task-create --spec "<bounded Task Spec and acceptance>" --json
orca orchestration worker-start --task <task_id> --worktree new-child --name <name> --agent codex --setup run --json
```

逐次复制回执中的完整 `run_id`、`task_id`、`dispatch_id` 和 worktree ID。不得保存自建 Dispatch/Terminal 映射，也不得因调用结果不确定而重复启动；先查询 Orca：

```powershell
orca orchestration dispatch-show --task <task_id> --json
orca orchestration worker-show --dispatch <dispatch_id> --json
orca orchestration worker-read --dispatch <dispatch_id> --limit 50 --json
```

## 3. 等待 worker_done 并运行项目 gate

```powershell
orca orchestration check --wait --types worker_done,escalation,question --timeout-ms 900000 --json
python -m tools.orca_automation gate specs/active/<task>.md --worktree <exact-worker-path>
```

超时或空 Delivery 只是检查点；继续查询原生 Task/Dispatch/Worker，不创建本地等待循环或 attempt。worker_done 是 gate 的入口，不是成功证据。gate 重新读取 Git 差异并实际运行验证命令；失败时停止 integrate，master 和 OpenSpec archive 状态不变，worktree 保留。

## 4. 成功 integrate、release 与精确清理

```powershell
python -m tools.orca_automation integrate specs/active/<task>.md --worktree <exact-worker-path> --parent <exact-parent-path>
orca orchestration worker-release --dispatch <dispatch_id> --json
orca orchestration check --ack <delivery_id> --json
orca worktree rm --worktree id:<repoId>::<exactWorktreePath> --force --json
```

`integrate` 必须先复跑 gate，再创建任务 commit、执行 `openspec archive <change-id> --yes`、运行 `openspec validate --all --strict --no-interactive`，最后通过 `merge-tree --write-tree` 冲突预检本地合流。只有 integrate Exit Code 0 才能 release 并删除 worktree。它不 push、不 reset、不修改 remote，也不自动解决冲突。

## 5. 失败、重试与恢复

- question/escalation：在同一 Orca Run 中取得真实决定；项目工具不猜答案。
- 已证明 failed/stopped：使用 `orca orchestration worker-start --task <task_id> --retry-of <dispatch_id> --worktree new-child --name <name> --agent codex --setup run --json`。placement 必须显式提供。
- `outcome_unknown`：运行 `orca orchestration worker-stop --dispatch <dispatch_id> --json` 后复查；或明确运行 `worker-abandon` 并接受它不执行远端、进程或文件系统动作。
- 已结算的成功或失败 worker：正常执行 `worker-release`。若回执为 `release_pending` 或 `release_unknown`，按回执的 recovery action 复查/重放；禁止用 `terminal close` 替代。
- gate、归档校验或合流失败：不得修改 master、不得归档成功状态、不得删除 worktree。报告完整 ID、命令、Exit Code 与仍存资源。

恢复会话只查询 Orca Run/Task/Dispatch/Worker/Worktree、OpenSpec 与 Git。`tools/orca_automation` 中不存在 wait/retry/release/Dispatch 状态机，也没有可反向控制流程的本地 ledger。
