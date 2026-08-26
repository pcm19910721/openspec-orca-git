## Why

不同项目需要一致的规格事实源和可监督的多代理协作方式，但把规则散落在具体业务仓库会造成路径耦合、重复建设和流程漂移。因此需要一个独立、可复制、默认安全的中文母版。

## What Changes

- 建立 OpenSpec 正式规格、变更和归档工作流。
- 提供根规则、标准文档树、目标项目模板和脱敏多项目清单。
- 提供支持 dry-run、默认不覆盖、可重复运行的 Python/PowerShell 应用工具。
- 提供结构、OpenSpec、项目映射及 Orca/Gemini 可选状态检查。
- 定义 Orca coordinator 与 worker 的完整受监督生命周期。

## Capabilities

### New Capabilities

- `project-governance`: 规则母版应用、多项目控制面、状态验证与 Orca 监督协作的可观察行为。

### Modified Capabilities

无。

## Impact

新增 `openspec/`、`docs/`、`templates/`、`control/`、`tools/` 和 `tests/`。运行时只依赖 Python 3 标准库、PowerShell 与全局 OpenSpec；Orca 按需使用，Gemini 不安装且仅保留未来适配说明。
