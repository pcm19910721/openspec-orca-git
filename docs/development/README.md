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

## 受监督执行合同开发

合同内核使用 Python 标准库和冻结数据类。新增策略时保持函数无外部副作用，并按[动作边界](../architecture/supervised-execution-actions.md)提供单一输入/输出职责；文件系统解析、manifest 读取和未来外部系统连接只能放入 [`adapters/`](../../tools/supervised_execution/adapters/)，领域代码通过 [`ports.py`](../../tools/supervised_execution/ports.py) 声明依赖。状态变化必须调用 `transition_policy.transition_task`，不能由 worker 或适配器直接赋值。

兼容模块只能重导出既有名称。新实现不得从 `models.py`、`validation.py`、`scope_lock.py`、`stop_policy.py` 或 `state_machine.py` 导入；应直接依赖对应细粒度动作。一个组合入口可以顺序调用多个纯动作，但不得把组合流程重新塞回单个动作，也不得让动作调用适配器。

定向测试按策略拆分在 `tests/test_supervised_execution_*.py`。Scenario 与自动化入口的单一追踪表见 [change 测试追踪矩阵](../../openspec/changes/define-supervised-execution-contract/test-traceability.md)；追踪测试会拒绝缺少 Scenario、Requirement 或不存在测试方法的矩阵。

提交完成证据前，先运行相关定向模块，再运行：

```powershell
python -m unittest discover -s tests -v
openspec validate define-supervised-execution-contract --strict --no-interactive
openspec validate --all --strict --no-interactive
```

## 评审清单

- 是否改变了规范性行为，且已更新 OpenSpec？
- 是否仍然默认不覆盖、不会越过目标路径？
- 生成或应用后的 `AGENTS.md` 是否与根 `AGENTS.md` 完全一致？
- 是否引入了机器专属路径、真实业务名称或第三方依赖？
- PowerShell 参数与 Python CLI 是否一致？
- 清单示例是否仍然脱敏且可通过校验？
- 测试和 `openspec validate --all --strict --no-interactive` 是否通过？
- 核心是否仍未导入 Git、Orca、`asyncio`、`subprocess`、`pathlib` 或 `project_template`，且规范动作未依赖兼容聚合外观？
- manifest 适配器和 dry-run 是否仍然只读且不执行清单命令？
- 规范和文档是否把 `PAUSED`、`ESCALATED`、`DONE` 明确描述为目标状态决策，而没有冒充外部状态已经改变？
- 状态转换是否只生成 Audit Event，且没有把事件生成描述为已经完成外部持久化？
