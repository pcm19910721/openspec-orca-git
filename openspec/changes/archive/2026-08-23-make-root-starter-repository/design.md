## Context

用户的实际使用方式是把整个文件夹复制或通过代码托管模板创建为新项目。现有实现把根仓库视为母版、把 `templates/project/` 视为目标项目，导致两个 AGENTS、两套 docs/config 和不一致风险。

## Goals / Non-Goals

**Goals:**

- 根目录复制后无需生成第二层结构即可被代理正确理解。
- 根 `AGENTS.md` 成为唯一规则源，并能路由不同任务到正确事实文件。
- 应用到已有项目的工具仍支持 dry-run、默认不覆盖和幂等。
- 项目身份可在复制后安全、可预览地原地初始化。

**Non-Goals:**

- 不自动删除复制来的 `.git`，只在文档中说明安全创建方式。
- 不自动执行项目清单里的验证命令或启动 Orca worker。
- 不安装 Gemini CLI，不引入第三方 Python 依赖。

## Decisions

1. 删除 `templates/project/`；应用工具使用显式白名单读取根规范文件。
2. `AGENTS.md` 和通用 docs 原样复制，只有 README 标题、OpenSpec 项目上下文和 `control/projects.json` 身份字段按项目名渲染。
3. 根 `control/projects.json` 使用合法的通用默认身份和根 workspace，因此复制后立即可验证。
4. 原地初始化只修改已知身份字段，支持 dry-run，并使用同目录临时文件原子替换。
5. 保留 `apply-template.ps1` 兼容已有项目；新增更符合最终项目语义的 `initialize-project.ps1` 和 `check-project.ps1`。

## Risks / Trade-offs

- 复制整个目录可能包含原 `.git`；文档明确推荐模板仓库功能或排除 `.git`，工具不擅自删除历史。
- 根 README 兼具首次使用说明和项目入口，初始化后只替换标题，不自动编写业务介绍。
- 显式复制白名单需要在新增标准文件时同步更新测试，但比递归复制历史报告或临时文件更可审计。
