# 架构

本项目骨架由四个职责面组成，全部以根目录文件为唯一真源：

1. **事实面**：`openspec/` 保存正式规格、活跃变更和归档历史。
2. **控制面**：`control/projects.json` 描述当前逻辑项目、workspace、角色、文档入口和验证命令。
3. **执行面**：`tools/` 负责安全初始化、把根规范文件应用到已有项目，以及验证结构和映射。
4. **协作面**：根 `AGENTS.md` 路由代理任务，Orca 管理 Run/Task、定向派发和消息生命周期。

根目录本身就是 Starter Repository，不存在第二套生成项目结构。应用工具通过显式白名单读取根 `AGENTS.md`、通用 docs、OpenSpec 基线和当前控制清单；只有项目身份字段会参数化。

项目清单使用 JSON，因为 Python 标准库即可准确解析。验证命令使用参数数组，只供审计和显式执行；读取清单不会自动运行命令或启动代理。

Orca 独占 Run、Task、Dispatch、Worker、Terminal 与 Worktree 的运行态。项目侧与 Orca 协作有关的 Python 仅位于 `tools/orca_automation/`，提供确定性的 `check`、`gate`、`integrate`；它不维护生命周期状态，也不包装 Orca 资源操作。
