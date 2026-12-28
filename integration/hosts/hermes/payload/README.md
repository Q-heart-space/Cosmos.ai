# Hermes 公开适配包

本包提供 Hermes 专家人格、MCP 薄代理与可校验的安装清单。能力核、业务数据和宿主授权不在包内。

在包根执行 `python payload/bootstrap/install.py --self-test`，再设置 `HERMES_HOME` 或使用 `--dest <Hermes 配置根>` 安装。安装器先校验全部载荷摘要，再写入目标；坏摘要或缺件拒写。

`mcp.qdr.json` 是未渲染模板。将 `${PYTHON}`、`${PLATFORM_CONFIG_DIR}`、`${QDR_ROOT}` 替换为本机真实值，只把 `qdr` 条目合并到 Hermes `config.yaml` 的 `mcp_servers`，保留原有条目。`QDR_ROOT` 指向另行安装且获授权的治理者根。专家人格仅描述角色，技能核由独立通道提供。

安装后须在目标 Hermes 版本实际核验 MCP 加载、授权、专家分发与同 trace 服务端回执。隔离安装、代理自检及文件落位不能证明真实会话通电。
