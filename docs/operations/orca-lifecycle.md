# Orca 受监督多代理生命周期

## 1. 建立 Run 与 Task

coordinator 先读取已校验的 OpenSpec change、`AGENTS.md` 和项目清单，为一次目标建立 Run，再把工作拆成有界 Task。每个 Task 必须包含目标、非目标、workspace、可修改范围、输入规格、验收场景、验证命令和完成回报格式。

## 2. 定向派发

coordinator 依据 `control/projects.json` 的 workspace `path`、`roles` 和 `docsEntry` 选择正确工作区。派发前核对路径属于总项目根、worker 角色允许、验证命令可审计。不得只凭终端标题猜测 workspace，也不得把任务发往示例路径。

## 3. 监听与决策

派发后 coordinator 持续监听该 Run 的三类消息：

- `question`：实现存在真实选择时，coordinator 根据规格回答并保留决策记录。
- `escalation`：权限、范围冲突、验证失败或外部阻塞；coordinator 解决、缩小范围或终止任务。
- `worker_done`：worker 提交三句执行摘要、修改文件、实际验证和遗留限制。

心跳只表示存活，不代表任务已验收。coordinator 不应把静默、终端退出或文件出现等同于完成。

## 4. 验收

coordinator 对照 Task 和 OpenSpec 场景审查差异，确认没有跨 workspace 修改，再明确执行或复核清单里的验证命令。失败时创建有界修复 Task 或让原 worker 继续，不能跳过失败直接归档。

## 5. 归档与释放

全部验收通过后，coordinator 更新任务状态、归档 OpenSpec change、运行全量严格校验，记录最终结果，然后释放 worker。worker 发送 `worker_done` 后停止对该 Task 的动作，等待新的 dispatch；不得自行轮询、扩展任务或无限启动代理。

## 命令生成边界

本项目已提供 `python -m tools.orca_automation <Task-Spec...>` 自动入口。它只使用当前 Orca 公共编排接口，按 `run-create → task-create → worker-start → check → worker-show → worker-release` 执行；默认只读预检，只有显式 `--execute` 才创建 worker，只有显式 `--merge` 才允许通过独立门禁后的本地提交与合流。

执行器不会自动回答 question/escalation，不会 push、reset 或解决冲突，失败时保留 worktree。完整参数、Git 基线要求和恢复语义见 [orca-automation.md](orca-automation.md)。`control/projects.json` 的验证清单只是允许且可审计的 argv，读取清单仍不会自动执行命令。
