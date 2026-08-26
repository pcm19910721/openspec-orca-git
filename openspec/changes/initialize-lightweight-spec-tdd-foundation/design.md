## Context

当前根 `AGENTS.md` 主要描述完整 OpenSpec/Orca 生命周期，项目尚无用于日常轻量子任务的独立规格目录和共享强类型契约目录。本 change 只初始化用户指定的开发底座，不清理既有 OpenSpec、工具或历史实现。

## Goals / Non-Goals

**Goals:**

- 用少量 Markdown 和 TypeScript 文件建立可直接复制的 Spec/TDD 工作方式。
- 把契约引用、文件范围、任务规模和自动化退出码固定为可审查边界。
- 在重复失败时停止盲目修改，同时保护共享工作区和既有未提交内容。

**Non-Goals:**

- 不实现调度器、代理角色、状态机或持久化。
- 已退役历史：本 change 实施时没有删除当时存在的 `tools/supervised_execution/`、对应 OpenSpec change 或文档；它们后来由 `retire-local-python-lifecycle` 退役，本句不构成现行保留要求。
- 不执行 Git reset、提交、推送或依赖安装。

## Decisions

### 1. 根 AGENTS 是唯一协作规则

直接替换根 `AGENTS.md`，不创建第二份规则模板。任务细节放在 `specs/active/`，长期强类型事实放在 `types/`，避免多处规则漂移。

### 2. Checklist 同时携带 Scope Lock 和验证入口

任务模板要求明确列出允许与禁止文件，并把 3~5 项执行步骤和测试命令放在同一文件中。这样每个子任务只有一个可审计执行入口，不增加 Task Contract 或状态机。

### 3. TDD 以进程退出码为事实

模板分别记录 RED 与 GREEN 命令结果，最终所有验证必须 Exit Code 0。文字说明只能作为补充，不能替代机器结果。

### 4. 三轮止损不自动破坏共享状态

第二轮同错触发预警，第三轮触发硬停止和新 Session。自动执行无目标的 `git reset` 可能覆盖用户或其他协作者修改，因此 reset 必须同时具备隔离任务、明确检查点和操作者授权；否则只停止并保留现场。

## Risks / Trade-offs

- [300 行或 3 文件限制不适合所有迁移] → 必须拆分子任务，不能静默放宽。
- [仅靠 Markdown 白名单无法从文件系统层强制阻断] → 当前由根 AGENTS 和验收检查执行；未来若需要机器强制，应另建独立 change 增加小型检查器。
- [示例 TypeScript 契约不匹配所有技术栈] → 它只演示结构，业务项目应通过独立契约任务替换或扩展。

## Migration Plan

1. 严格校验本 change。
2. 创建目录与模板、契约示例并替换根 AGENTS。
3. 检查实际文件树、任务模板结构和类型契约内容。
4. 运行 change 与全量 OpenSpec 严格校验；不在本任务中归档。
