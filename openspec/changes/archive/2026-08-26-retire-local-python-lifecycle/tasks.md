## 1. 规格与边界测试

- [x] 1.1 建立全部 3-5-300 Task Specs，机器校验合同、依赖、Allowed/Forbidden Files 和验证 argv。
- [x] 1.2 扩展 Orca 原生边界测试，先证明 `tools/supervised_execution/` 与旧 dry-run 仍存在而取得预期 RED。

## 2. 旧实现和专用测试退役

- [x] 2.1 按顺序删除本地合同/范围/预算/恢复/状态/审计模型、兼容外观、适配器和 dry-run 入口。
- [x] 2.2 删除 6 个只验证本地 supervised-execution 生命周期的测试模块。
- [x] 2.3 每个删除批次只修改 Task Spec 明示的 1~2 个目标文件，并验证文件已不存在。

## 3. 现行事实源收口

- [x] 3.1 更新架构、开发、运行文档，不再宣传本地状态机或 dry-run。
- [x] 3.2 从 Starter 复制白名单删除旧动作文档，并保留项目模板回归。
- [x] 3.3 删除冲突的未归档 `define-supervised-execution-contract` change；为较早的 foundation change 加历史说明，不改 archive。

## 4. 验证与归档

- [x] 4.1 边界测试 GREEN，证明项目 Orca CLI 只有 check/gate/integrate 且无 lifecycle/ledger 能力。
- [x] 4.2 执行全部 Task Spec 验证、`openspec validate --all --strict --no-interactive` 和控制面 Orca 单元测试，全部 Exit Code 0。
- [x] 4.3 审计现行代码、tests、docs、正式 specs 与 active changes；归档本 change 并再次全量严格校验。

完成证据（2026-08-26）：31 个 Task Spec 合同/依赖校验 Exit Code 0；逐 Task 验证全部 Exit Code 0；实际每个 Task 最多 3 文件且 diff 不超过 300 行；边界 RED Exit Code 1，GREEN 3 项通过、Exit Code 0。全量验证与归档后复验记录以最终命令输出为准。
