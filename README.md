# 项目 Starter Repository

这是一个可直接复制为新项目的中文 Starter Repository。根目录就是项目骨架，不会再生成第二套目录；唯一的根 `AGENTS.md` 负责告诉代理如何启动任务、读取事实、选择 workspace、使用 OpenSpec、参与 Orca 协作并完成验收。

## 最快开始

推荐使用代码托管平台的“从模板创建仓库”功能，或者复制除 `.git` 外的全部内容。不要把 Starter 的 Git 历史或 remote 无意带进新项目。

复制后可以立即工作；默认 `control/projects.json` 已把项目根 `.` 声明为合法 workspace。建议先预览项目身份初始化：

```powershell
.\tools\initialize-project.ps1 -Root . -ProjectName '示例项目' -ProjectId 'sample-project' -DryRun
```

确认后执行并检查：

```powershell
.\tools\initialize-project.ps1 -Root . -ProjectName '示例项目' -ProjectId 'sample-project'
.\tools\check-project.ps1 -Root .
```

初始化只更新 README 标题、OpenSpec 项目上下文和 `control/projects.json` 身份字段，不修改业务代码、不执行清单命令、不启动代理。

## 代理如何理解项目

代理进入项目后从根 `AGENTS.md` 开始，依次确认：

1. 当前任务和适用规则；
2. `control/projects.json` 中的 workspace、角色和验证入口；
3. `openspec/specs/` 的当前行为与 `openspec/changes/` 的预期增量；
4. 任务类型对应的 `docs/` 分类；
5. 允许修改的范围和完成前验证。

根 `AGENTS.md` 是唯一规则源，不存在另一份生成用 AGENTS 模板。

## 从聊天到真正开始做

你可以先讲遇到的问题、哪里不好用、有哪些想法，和代理一起把事情聊清楚。**讨论不是正式需求**：在这一步，代理可以分析、复述和追问，但不会因为你随口提出一个设想，就创建规格、工作区或开始改文件。

当事情已经比较清楚时，代理会先给你一份一屏可读的**通俗确认单**，说明：

- 现在遇到什么问题，希望最后得到什么结果；
- 这次会做什么、不会做什么；
- 完成后你可以怎样操作、看到什么结果；
- 还有哪些会影响范围的事情没有确定。

接下来有两次彼此独立的确认：

1. **需求正式化确认**：你确认上面的意思准确，并明确要求整理成正式规格。代理这时只创建或更新 OpenSpec，交给你审阅；这**不等于实施授权**。
2. **实施确认**：OpenSpec 通过严格校验后，代理再用通俗语言说明最终范围和验收方法。只有你确认规格准确并明确要求开始实施，才会建立 Task Spec，并按需进入 Orca、Worktree、测试和修改流程。

如果你在审阅 OpenSpec 时改变了目标、范围或验收方法，代理会先更新规格和通俗说明，再重新取得实施确认，不会拿旧确认直接开工。

## 项目结构

```text
AGENTS.md                         # 唯一代理规则与任务路由
control/
  projects.json                  # 当前项目控制面，复制后立即有效
  projects.example.json          # 脱敏多 workspace 示例
docs/
  README.md                      # 文档导航
  architecture/README.md         # 边界、组件、接口、数据、依赖
  development/README.md          # 开发、测试和评审约定
  operations/README.md           # 运行、发布、排障和 Orca 流程
  decisions/README.md            # 架构决策记录
  requirements/README.md         # 正式规格索引
  changes/README.md              # 活跃与归档变更索引
openspec/
  config.yaml                    # OpenSpec 上下文与制品规则
  specs/                         # 已生效行为事实源
  changes/                       # 活跃变更和 archive 历史
tools/
  initialize-project.ps1         # 原地项目身份初始化
  apply-template.ps1             # 把根规范文件安全应用到已有目录
  check-project.ps1              # 项目结构、工具和映射检查
tests/                            # 治理工具自动化测试
```

## 日常流程

1. **提出变化**：`openspec new change <kebab-case-name>`。
2. **完成规划**：按 `openspec status --change <name>` 完成 proposal、specs、design、tasks。
3. **严格校验**：`openspec validate <name> --strict --no-interactive`。
4. **受监督实现**：Orca coordinator 依据项目清单创建 Run/Task 并定向派发；单人模式也读取相同事实源。
5. **验收**：对照 Scenario、tasks 和 workspace validation 检查实际结果。
6. **归档**：`openspec archive <name> --yes`，再做全量严格校验。

OpenSpec 负责“应当实现什么”；Orca 负责“谁在何处、以何种监督方式完成”。Orca 不替代规格评审，OpenSpec 也不自动启动代理。

## 应用到已有项目

如果不复制整个 Starter，而是给已有项目补充治理结构，先预览：

```powershell
.\tools\apply-template.ps1 -TargetPath '<目标目录>' -ProjectName '示例项目' -DryRun -Json
```

确认后去掉 `-DryRun`。工具从根目录规范文件白名单复制，默认不覆盖不同内容的已有文件；冲突需要人工合并，只有显式 `-Overwrite` 才覆盖。

## 多项目和普通文件夹

`control/projects.json` 可以描述一个逻辑项目下的多个代码仓库或普通文件夹。每个 workspace 声明相对路径、类型、角色、文档入口和参数数组形式的验证命令。扩展前参考 `control/projects.example.json`；验证器只检查命令，不自动执行。

## 可选工具状态

- OpenSpec 1.10.0 或更高版本是规格校验的必需工具。
- Orca CLI 仅在受监督多代理协作时需要；缺失时单人/OpenSpec 流程仍可用。
- Gemini CLI 未安装是允许状态，本项目不会自行安装；未来适配必须单独授权且不能取代 OpenSpec 事实源。

## 验证入口

以下命令要求 `python` 指向 Python 3.10+；Windows 可用已安装的新版本 launcher（例如 `py -3.14`）替代 `python`。

```powershell
python -m unittest discover -s tests -v
openspec validate --all --strict --no-interactive
.\tools\check-project.ps1 -Root .
```

文档入口见 `docs/README.md`，Orca 完整生命周期见 `docs/operations/orca-lifecycle.md`。

## Orca 原生协调与项目门禁

复制并填写 `specs/templates/task_spec.template.md` 后，项目工具先做只读确定性检查：

```powershell
python -m tools.orca_automation check specs/active/<task>.md
```

coordinator 先读取 `orca skills get orca-cli`，需要结构化协调时再读取 `orca skills get orchestration`，然后直接使用 Orca 原生命令创建 Run/Task、启动 worker 并处理 Dispatch。项目 Python 不创建、等待、重试、release 或清理 Orca 资源。

收到 `worker_done` 后，对 Orca 回执中的精确 worktree 运行 `gate`；只有门禁 Exit Code 0 才运行 `integrate`。成功合流后 coordinator 执行 `worker-release`，最后以完整精确 ID 调用 `orca worktree rm`。失败时 master、OpenSpec archive 状态和 worktree 保持不变。完整顺序见 `docs/operations/orca-automation.md`。
