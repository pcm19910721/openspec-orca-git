# 验证记录

验证日期：2026-08-23（Asia/Shanghai）

| 命令或检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests -v` | 通过，8 项测试，0 失败（约 0.10 秒） |
| `openspec validate make-root-starter-repository --strict --no-interactive` | 归档前严格校验通过 |
| `openspec archive make-root-starter-repository --yes` | 成功，主规格新增 3 项 Requirement、修改 2 项 Requirement |
| `openspec archive rename-starter-requirement --yes` | 成功，正式 Requirement 纯重命名 1 项，与 Starter 术语一致 |
| `openspec validate --all --strict --no-interactive` | 两次归档后均通过，1 个正式 spec，0 失败 |
| `.\tools\check-project.ps1 -Root . -Json` | `ok: true`；当前清单、OpenSpec 1.10.0 与结构有效 |
| `apply-template.ps1` dry-run | 通过；目标目录未创建，16 个根规范文件均报告 `would-create` |
| PowerShell 生成与初始化端到端 | 生成、三文件身份 dry-run/更新、目标严格校验全部通过 |
| 归档后再次生成项目 | 通过；16 个文件创建，生成项目 OpenSpec 严格校验通过 |
| 根/生成项目 AGENTS SHA-256 | 完全一致：`8D4A5340D96AA13FCEDB6FCF8AD39F845EFC483DD3CA1A730865313373DFD917` |
| 重复模板检查 | `templates/` 不存在，根 `AGENTS.md` 是唯一项目规则源 |

自动化测试覆盖默认根清单、生成清单、dry-run、默认不覆盖、重复运行、非法目标/项目名、非法清单、唯一 AGENTS 和原地初始化。所有临时端到端目标均已清理；工具没有自动执行清单命令、启动代理或安装 Gemini CLI。
