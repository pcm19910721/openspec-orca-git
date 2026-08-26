# Starter Repository 实现报告

日期：2026-08-23（Asia/Shanghai）

## 当前结果

仓库根目录现在就是可直接复制的新项目骨架，不再区分“母版仓库”和“生成后的项目”。根 `AGENTS.md` 是唯一代理规则源，`control/projects.json` 是立即有效的当前项目控制面，OpenSpec 正式规格已经归档 Starter 架构变化。

## 主要修改

- 重写根 `AGENTS.md`：加入任务启动协议、事实优先级、项目地图、任务路由、OpenSpec/Orca 生命周期、安全规则和完成前检查。
- 重写根 `README.md`：说明模板仓库/排除 `.git` 的复制方式、原地初始化、日常流程和现有项目应用方式。
- 新增 `control/projects.json`，默认把根目录声明为 `project-root`；保留 `projects.example.json` 作为脱敏多 workspace 示例。
- 删除整个 `templates/project/` 重复结构，避免第二份 AGENTS、docs、OpenSpec 和清单漂移。
- 重构 `tools/project_template.py`，从 16 个根规范文件的显式白名单复制；AGENTS 原样复制，只有项目身份字段参数化。
- 新增 `initialize-project.ps1`，支持身份更新 dry-run；新增 `check-project.ps1`，保留 `check-template.ps1` 兼容入口。
- 自动化测试增加到 8 项，包含根清单、唯一 AGENTS 和原地初始化。
- 新增 ADR-0002，记录“根目录就是 Starter、根 AGENTS 单一真源”的决策。
- OpenSpec change `make-root-starter-repository` 已归档为 `2026-08-23-make-root-starter-repository`；后续纯命名 change `rename-starter-requirement` 也已归档，正式 Requirement 不再沿用“母版”标题。

## 核心设计

项目复制后即使尚未修改名称，也能通过默认清单定位根 workspace 并执行严格规格校验。首次初始化只更新 README 一级标题、OpenSpec `Project` 上下文和清单 `portfolio` 的名称/ID；应用到已有项目时仍默认不覆盖，写入使用同目录临时文件原子替换。

OpenSpec 继续负责可观察行为事实，Orca 继续负责有界 Run/Task、定向派发和消息闭环。清单命令只供审计和明确执行；Gemini 未安装仍是允许状态。

## 实际验证

1. 8 项 `unittest` 全部通过。
2. Starter 架构 change 归档前严格校验通过并成功归档。
3. 全量 OpenSpec 严格校验通过，1 个正式 spec，0 失败。
4. 当前项目状态检查 `ok: true`，OpenSpec 1.10.0、Orca 可用、Gemini 未安装且允许。
5. PowerShell dry-run 没有创建目标；实际生成 16 个规范文件。
6. 原地初始化 dry-run 没有改文件，正式执行只更新 3 个身份文件。
7. 归档后生成项目的结构、清单和正式 spec 均严格校验通过。
8. 根与生成项目的 AGENTS SHA-256 完全一致，重复 `templates/` 已删除。

## 遗留限制

- 直接文件复制时必须排除 `.git`，或使用代码托管平台的模板仓库功能；工具不会擅自删除 Git 历史。
- 现有项目的冲突文件仍需人工合并，显式 `-Overwrite` 才允许覆盖。
- 业务项目应根据实际技术栈扩展 `control/projects.json` 的验证命令和业务测试目录。
- 工具不自动执行清单命令、不自动启动 Orca worker，也不安装 Gemini CLI。
- 本地 Git 仍无 commit 和 remote，版本化策略由项目所有者决定。
