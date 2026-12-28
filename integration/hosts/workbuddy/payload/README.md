# WorkBuddy 公开适配包

本包把 WorkBuddy 的专家人格、治理插件和 MCP 薄代理装入用户指定的配置目录。它不包含 Q博士治理者服务、技能本体、业务数据或宿主授信。

## 安装与配置

1. 在包目录执行 `python payload/bootstrap/install.py --self-test`，确认本机解释器和载荷可用。
2. 执行 `python payload/bootstrap/install.py --dest <WorkBuddy 配置目录>`；安装器先核验清单内全部 SHA-256，再写入目标，坏摘要或缺件拒写。
3. `mcp.qdr.json` 是尚未渲染的模板。把 `${PYTHON}`、`${PLATFORM_CONFIG_DIR}`、`${QDR_ROOT}` 换成本机真实值，然后仅将 `mcpServers.qdr` 合并进 WorkBuddy 的 MCP 配置，保留其他服务器条目。`QDR_ROOT` 必须指向含 `scripts/qdr_router.py` 与 MCP 能力服务的已授权治理者根。
4. 在 WorkBuddy 中审阅并授信新 MCP 条目，重载会话。修改条目内容后需按宿主规则重新授信。治理插件也须由宿主实际加载；文件落位不等于 hook 通电。

## 验证边界

- 清单和安装器自检只证明文件完整、目标可写及隔离安装路径可运行。
- 安装后的 `qdr_mcp_proxy.py --self-test` 只证明共享实现能导入；业务调用需要真实 QDR 服务与授权。
- 真实接入须取得 WorkBuddy 侧 MCP 加载、治理 hook 注入及服务端同一 trace 的调用回执。缺任一项，状态保持未判定。

权威来源、逐件摘要和公开语义改写见包根 `PROVENANCE.md`。
