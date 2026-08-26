## 1. 协作宪法

- [x] 1.1 重写根 `AGENTS.md`，纳入契约先行、3-5-300、Scope Lock、Exit Code 0 验收和安全三轮止损，并通过关键规则文本检查验证。

## 2. 规格目录与模板

- [x] 2.1 创建 `specs/templates/`、`specs/active/`、`specs/archive/` 及标准任务模板，检查目录存在且模板包含目标、契约、范围、3~5 项 Checklist 和验证命令。

## 3. 强类型契约

- [x] 3.1 创建 `types/api_contract.ts`，提供通用 `ApiResponse<T>`、错误结构和业务请求/响应契约示例，并通过 TypeScript 结构文本检查验证。

## 4. 集成验证

- [x] 4.1 检查生成文件树与实际修改范围，运行 `openspec validate initialize-lightweight-spec-tdd-foundation --strict --no-interactive`、`openspec validate --all --strict --no-interactive` 和适用项目验证，记录每条命令退出码。

完成证据（2026-08-26）：结构与模板检查退出码 0，模板包含 5 项 Checklist；change 严格校验退出码 0；全量 OpenSpec 严格校验退出码 0，3 项通过；`tools/check-project.ps1 -Root . -Json` 退出码 0；`py -3.14 -m unittest discover -s tests -v` 退出码 0，61 项通过。已退役历史：当时默认 `python` 指向 3.8.6，旧 `tools/supervised_execution/revision_validation.py` 触发了 Python 3.9+ 注解兼容问题；该 package 后由 `retire-local-python-lifecycle` 删除，此记录只保留当次验证事实，不是现行入口。
