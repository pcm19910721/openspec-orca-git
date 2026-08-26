# 开发与变更约定

## 本地要求

- PowerShell 7 或 Windows PowerShell 5.1
- Python 3.10 或更高版本（只使用标准库）
- OpenSpec CLI 1.10.0 或更高版本
- Orca CLI 仅在执行受监督多代理协作时需要

## 开发流程

运行 `python --version` 确认当前 PATH 指向 3.10+。Windows 若 `python` 仍指向旧版本，可使用 Python Launcher 选择已安装的新版本，例如本机的 `py -3.14`；项目不会自行安装或切换解释器。

先在 OpenSpec change 中声明行为变化和验收场景，再修改模板、工具与文档。工具代码保持小而可审计；路径必须先解析和校验，写文件使用同目录临时文件加原子替换。

自动化测试使用 `unittest`，临时文件固定建在仓库内的测试临时区域并在结束后删除。至少验证 dry-run、默认不覆盖、重复运行、非法目标、非法清单、根 AGENTS 单一真源和原地身份初始化。

## Orca 项目门禁开发

`tools/orca_automation/` 只维护 `check`、`gate`、`integrate` 的确定性项目逻辑。新增规则必须绑定 Task Spec/OpenSpec/Git 或精确 worktree 验证，不得加入 Orca wait、retry、release、cleanup、资源映射或本地状态持久化。

## 评审清单

- 是否改变了规范性行为，且已更新 OpenSpec？
- 是否仍然默认不覆盖、不会越过目标路径？
- 生成或应用后的 `AGENTS.md` 是否与根 `AGENTS.md` 完全一致？
- 是否引入了机器专属路径、真实业务名称或第三方依赖？
- PowerShell 参数与 Python CLI 是否一致？
- 清单示例是否仍然脱敏且可通过校验？
- 测试和 `openspec validate --all --strict --no-interactive` 是否通过？
- 项目 Orca CLI 是否仍只暴露 `check`、`gate`、`integrate`？
- 实现是否未导入或调用 Orca 生命周期命令，且未增加本地 ledger、attempt、wait/retry/release/cleanup？
