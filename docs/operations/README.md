# 运行与维护

## 常用入口

Orca 原生生命周期与项目门禁见 [Orca 原生 coordinator 操作指南](orca-automation.md)。coordinator 直接调用 Orca 管理 Run/Task/Dispatch/Worker/Worktree；项目 Python 只提供确定性 `check`、`gate`、`integrate`。

```powershell
# 首次项目身份初始化预览
.\tools\initialize-project.ps1 -Root . -ProjectName '<项目名>' -ProjectId '<项目-id>' -DryRun

# 应用到已有项目的预览
.\tools\apply-template.ps1 -TargetPath '<目标目录>' -ProjectName '<项目名>' -DryRun

# 应用模板
.\tools\apply-template.ps1 -TargetPath '<目标目录>' -ProjectName '<项目名>'

# 检查当前项目
.\tools\check-project.ps1 -Root .

# 测试
python -m unittest discover -s tests -v

# 只读 Task Contract dry-run（输入可为单个合同或合同数组）
python -m tools.supervised_execution.dry_run .\contracts.json --manifest .\control\projects.json
```

合同 dry-run 的标准输出只包含 `diagnostics`、`dependencyCycles` 和 `scopeConflicts`。无诊断且无未串行化范围冲突时退出码为 0；发现合同诊断或范围冲突时为 1；输入/manifest 无法读取或解析时为 2。该入口只读取合同和 manifest，不执行合同或清单中的命令，不修改 workspace，不创建代理，也不改变 Task 状态。

`dry_run` 是多个细粒度只读动作的便利组合，不是调度或执行 API；外部适配器应直接调用[动作边界](../architecture/supervised-execution-actions.md)中的窄接口。

若 Scope Lock、预算或硬停止策略返回拒绝/暂停/升级，当前实现只提供领域决策和审计数据。`PAUSED`、`ESCALATED` 和 `DONE` 是目标状态决策，不等于外部状态已经改变；`retry_allowed=False` 不等于进程已经停止；生成 Audit Event 也不等于事件已经持久化。外部操作者或后续适配器必须兑现这些指令、保留现场并按 coordinator 决定处理。

`tools/supervised_execution/` 不持久化 Task/证据/审计，不管理 worktree、不执行命令、不调度并发、不解决冲突或合并分支。外部生命周期由 Orca 原生资源承担，项目门禁不会自动 reset、push 或删除失败现场。

状态入口把 OpenSpec 缺失或版本过低视为错误；Orca 缺失会给出不破坏本地工作的警告；Gemini 缺失是正常的可选状态。

Orca 的事实源边界见 [orca-lifecycle.md](orca-lifecycle.md)，原生 coordinator 命令顺序见 [orca-automation.md](orca-automation.md)。

当前 Starter 版本的实际自检证据见 [verification-record.md](verification-record.md)。
完整实现清单与限制见 [implementation-report.md](implementation-report.md)。
