## Why

当前治理规则要求新需求在实施前进入 OpenSpec，但没有区分自由讨论、需求正式化和实施授权，也没有要求代理以非技术语言向用户解释范围与验收标准。这会让普通对话被误判为执行指令，或让用户在看不懂规格术语的情况下被要求确认需求。

## What Changes

- 增加三阶段需求进入门禁：自由讨论、OpenSpec 正式化、实施执行。
- 自由讨论默认不授权创建 OpenSpec、Task Spec、Orca 资源、Worktree 或实现修改。
- 在正式化前，代理必须提供通俗确认单，说明问题、目标结果、范围内、范围外、可直接操作的验收方式和未决事项。
- 只有用户明确要求正式化时，才创建或更新 OpenSpec；该确认不等于实施授权。
- OpenSpec 完成后，代理必须再用通俗语言解释最终效果、边界和验收方式，并在用户明确确认规格且要求开始实施后，才进入 Task Spec、Orca 和 Worktree 流程。
- 讨论中出现会改变范围或验收的未决事项时，流程保持在讨论或规格审阅阶段，不得自行补全决定。
- 非目标：不改变既有 OpenSpec 制品结构、Task Spec 的 3-5-300 约束、Orca 生命周期、Git 合流门禁或强类型契约。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `project-governance`：增加对话式需求进入门禁、通俗确认单以及正式化与实施的独立用户确认要求。

## Impact

- 受影响 workspace：`project-root`。
- 预计更新根 `AGENTS.md`、中文使用入口和开发约定，并增加可自动检查的治理规则测试。
- 不修改 `types/` 契约，不增加运行时依赖，不调用 Orca，不创建或清理 Worktree，不执行 Git 合流。
- 本 change 的创建只完成需求正式化；实现必须等待用户审阅并明确授权。
