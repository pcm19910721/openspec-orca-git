# 多项目控制面

`projects.json` 是当前项目的有效控制面，描述一个逻辑总项目以及一个或多个代码仓库或普通文件夹。Starter 复制后默认把根目录 `.` 声明为 `project-root`，无需初始化即可被验证和派发；项目名称和 ID 可通过初始化工具更新。

`projects.example.json` 只展示脱敏的多 workspace 配置，不是当前项目事实源。总项目只是协调边界，不等同于任一业务仓库。

字段约定：

- `schemaVersion`：当前固定为 `1`。
- `portfolio`：总项目的稳定 ID、显示名与文档入口。
- `workspaces[].kind`：`repository` 或 `folder`。
- `workspaces[].path`：相对总项目根的路径，允许 `.`，禁止绝对路径和 `..`。
- `workspaces[].roles`：`owner`、`coordinator`、`worker`、`reviewer`、`observer` 的非空组合。
- `workspaces[].docsEntry`：相对该 workspace 的文档入口。
- `workspaces[].validation`：名称、参数数组 `command` 与相对工作目录 `cwd`。

验证器不会执行 `command`。coordinator 或 CI 审计后再在声明的 workspace 内明确运行。
