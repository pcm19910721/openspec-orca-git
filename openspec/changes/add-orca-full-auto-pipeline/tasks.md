## 1. 机器合同

- [x] 1.1 增加 `types/` JSON Schema 与 Task Spec 解析/校验模块，并以定向测试验证必填字段、3-5-300、契约只读、路径和依赖诊断。
- [x] 1.2 把 Task Spec 模板升级为带固定标记的机器 JSON 合同，并用模板解析测试证明复制后可被执行器读取。

## 2. Orca 公共接口适配

- [x] 2.1 实现只通过 argv 调用 Orca/Git/验证命令的窄客户端，并以 fake process 测试 JSON 信封、非零退出码、超时和无 shell 执行。
- [x] 2.2 实现执行前预检，验证 Orca runtime、清单 workspace、非空 Git HEAD 和干净父工作区；用当前无基线仓库验证其在创建 Run 前安全失败。

## 3. 自动执行与门禁

- [x] 3.1 实现稳定拓扑排序、Run/Task 创建、`worker-start new-child`、消息等待和 worker 释放，并用 fake Orca 生命周期测试依赖顺序与 worker_done 匹配。
- [x] 3.2 实现 worker worktree 的 Scope Lock、3 文件/300 行和验证 argv 独立门禁，并以越界文件及非零验证命令测试拒绝行为。
- [x] 3.3 实现显式 `--execute`、`--merge`、`--cleanup` 模式、任务 commit/父分支合流和最多 3 次失败停止；验证默认模式不产生 Orca/Git 写入且失败不 reset、不 push、不删除 worktree。

## 4. 项目入口与验收

- [x] 4.1 更新运行文档和项目入口，明确真实命令、权限层级、无基线恢复步骤和旧纯决策模块边界，并通过项目结构检查。
- [x] 4.2 运行定向测试、全量 unittest、change 严格校验、全量 OpenSpec 严格校验以及真实 `orca status --json`/流水线只读预检，记录所有退出码。
  - 新增 Orca 自动化定向测试：21 项通过，Exit Code 0。
  - Python 3.14.6 全量 unittest：82 项通过，Exit Code 0。
  - `openspec validate add-orca-full-auto-pipeline --strict --no-interactive`：Exit Code 0。
  - `openspec validate --all --strict --no-interactive`：4 项通过，Exit Code 0。
  - `tools/check-project.ps1 -Root . -Json`：结构、OpenSpec 与 Orca 检查通过，Exit Code 0。
  - 真实 Orca 只读预检：按预期因缺少首个 Git commit 返回 Exit Code 2；前后 Run 均为 2 个且 ID 完全一致，证明未创建 Run。
  - 默认 `python` 为 3.8.6，旧合同内核全量测试不兼容；最低版本已如实改为 Python 3.10+，未把该失败冒充通过。

## 5. 真实闭环加固

- [ ] 5.1 在 Orca 非零退出时先解析并保留完整 JSON 回执，使启动阶段、Dispatch、effects 与 residualResources 可被确定性恢复。
- [ ] 5.2 将 `worker-start` 恢复改为有界对账状态机：优先使用精确回执，其次等待唯一 Run/Task Dispatch，拒绝未知或歧义副作用且不重复启动。
- [ ] 5.3 在父工作区变更前完成 worker commit 合流冲突预检，并验证 merge commit 父节点与最终干净状态。
- [ ] 5.4 运行真实 Orca 成功闭环与受控失败闭环，记录 Run/Task/Dispatch、Exit Code、合流、清理和失败现场保留证据。
