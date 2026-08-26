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

# 项目确定性门禁
python -m tools.orca_automation check specs/active/<task>.md
python -m tools.orca_automation gate specs/active/<task>.md --worktree <exact-worker-path>
python -m tools.orca_automation integrate specs/active/<task>.md --worktree <exact-worker-path> --parent <exact-parent-path>
```

这些项目命令不创建、等待、重试、释放或清理 Orca 资源。外部生命周期只由 Orca 原生资源承担；项目门禁不会自动 reset、push 或删除失败现场。

状态入口把 OpenSpec 缺失或版本过低视为错误；Orca 缺失会给出不破坏本地工作的警告；Gemini 缺失是正常的可选状态。

Orca 的事实源边界见 [orca-lifecycle.md](orca-lifecycle.md)，原生 coordinator 命令顺序见 [orca-automation.md](orca-automation.md)。

当前 Starter 版本的实际自检证据见 [verification-record.md](verification-record.md)。
完整实现清单与限制见 [implementation-report.md](implementation-report.md)。
