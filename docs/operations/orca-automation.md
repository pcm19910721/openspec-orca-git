# Orca 全自动规格执行

本入口把 OpenSpec 和单文件 Task Spec 转换为 Orca 的真实受监督执行生命周期。OpenSpec 定义行为，Task Spec 锁定契约、文件和验证，Orca 负责 Run、Task、隔离 worktree 与 worker；最终是否通过由父 coordinator 独立读取 Git 差异并重新执行验证命令决定。

## 前置条件

1. Orca 正在运行，并已启用 Experimental 中的 orchestration 能力。
2. 当前版本接口包含 `run-create`、`task-create`、`worker-start`、`check`、`worker-show` 和 `worker-release`。
3. 仓库已有经过人工审查的非空 Git 基线 commit，父工作区完全干净。
4. Codex 或 Claude 已在 Orca 中可启动；Task Spec 的 `agent` 只能选择两者之一。
5. 相关 OpenSpec、`types/` 契约和 Task Spec 已进入基线，因为新 worktree 从 Git 基线派生。

当前仓库在首次 commit 前只能做合同和单元测试；执行预检会明确返回“Git baseline commit is missing”，且不会创建 Orca Run。

## 单文件 Task Spec

从 `specs/templates/task_spec.template.md` 复制到 `specs/active/`。固定标记内必须是符合 `types/orca_task_contract.schema.json` 的 JSON：

- `allowedFiles` 只能是 1~3 个精确相对文件，不能使用目录或通配符。
- `checklist` 只能有 3~5 项。
- `validation` 必须是 argv 数组列表，不经过 shell。
- 普通 `implementation` 任务只能读取 `contractRefs`，不得把 `types/` 文件列为可写。
- `dependsOn` 只能引用本次命令同时提供的 Task Spec。

## 权限层级

默认命令只读校验合同、Orca runtime、workspace、契约文件、Git HEAD 和父工作区：

```powershell
python -m tools.orca_automation specs/active/my-task.md
```

启动一个隔离 worker，但通过门禁后保留 worktree，不提交或合流：

```powershell
python -m tools.orca_automation specs/active/my-task.md --execute
```

完整本地自动流程；`--merge` 隐含执行，多个依赖任务必须使用该模式：

```powershell
python -m tools.orca_automation `
  specs/active/task-a.md `
  specs/active/task-b.md `
  --merge --cleanup
```

| 选项 | Orca 状态 | Git commit/merge | 删除成功 worktree | 远端 push |
|---|---:|---:|---:|---:|
| 默认 | 否 | 否 | 否 | 否 |
| `--execute` | 是 | 否 | 否 | 否 |
| `--merge` | 是 | 是 | 否 | 否 |
| `--merge --cleanup` | 是 | 是 | 仅全部成功后 | 否 |

## 实际生命周期

```text
run-create → task-create → worker-start new-child --setup run
          → check --wait → worker-show → 独立 Scope/TDD 门禁
          → worker-release → 可选 commit/merge → 可选 worktree rm
```

每个 Delivery 在处理并释放 worker 后显式 ack。`worker_done` 只允许进入门禁；门禁重新读取 `git status`/`git diff --numstat`，并在 worker worktree 中逐条直接运行验证 argv。任何越界、超过 3 文件/300 行或 Exit Code 非 0 都拒绝合流。

## 失败与恢复

- question 或 escalation 会暂停自动流程并保留 worker，等待真实决定。
- 已明确失败的 worker terminal 通过 `worker-release` 释放；worktree 保留。
- 同一 Task 最多 3 次失败尝试；耗尽后停止。
- 合并冲突、门禁失败或 CLI 错误不会触发 `git reset`、push 或 worktree 删除。
- 只有全流程成功且显式提供 `--cleanup` 才调用 `orca worktree rm`。

`tools/supervised_execution/` 仍是历史纯决策合同内核，不会启动 Orca，也不是本流水线入口。后续删除它必须通过独立变更完成，避免把迁移和自动执行混成一次破坏性改动。
