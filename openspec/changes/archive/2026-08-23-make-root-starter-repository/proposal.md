## Why

当前仓库同时维护根规则和 `templates/project/` 中的第二套生成规则，复制整个文件夹后仍需要理解“母版”和“目标项目”的差异，容易造成 AGENTS 内容漂移。用户希望把仓库直接复制或作为模板创建新项目，并立即使用同一套规则。

## What Changes

- 把根目录定义为可直接使用的 Starter Repository，而不是生成另一套项目的母版仓库。
- 以根 `AGENTS.md` 作为唯一代理规则源，增加启动协议、项目地图、任务路由、事实优先级和完成检查。
- 提供开箱可用的 `control/projects.json`，保留多 workspace 脱敏示例。
- 移除重复的 `templates/project/`，让应用工具从根目录规范文件复制并只参数化项目身份。
- 提供支持 dry-run 的原地项目初始化入口和统一项目状态检查入口。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `project-governance`: 将双层母版/目标项目模式改为单一真源的直接可用项目骨架，并增加代理任务路由和原地初始化行为。

## Impact

影响根 README/AGENTS、control、docs、工具和测试；删除 `templates/project/` 重复文件。保留 OpenSpec 正式规格、Orca 监督边界、默认不覆盖和不安装 Gemini 的既有约束。
