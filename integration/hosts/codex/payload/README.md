# Codex 宿主适配产物

> **版本**：v1.2 | **类型**：🛠️ | **日期**：2026-10-08 | **状态**：活跃
> **用途**：让 Q博士 能力在 **Codex** 上跑起来的接入产物——技能（`~/.codex/skills`，由 `skill-sync` 分发）+ **MCP 注册片段**（`mcp.toml.snippet`）。
> **依赖**：main（`scripts/qdr_mcp_server.py`·`scripts/host_adapter_deploy.py`）· `descriptors/platform_deploy.json`
> **Consumed by**: `host_adapter_deploy.py --host codex`
> **Limitations**: ①Codex 非交互会话下 MCP 工具受**信任门禁**（`approvalPolicy`）约束——桌面会话批准后才可见；②TOML 格式**不由 `host_adapter_deploy.py` 代写**（描述符只给 snippet·落位须人工/专用工具）；③supervisor 能自动恢复其管理的 worker，但若 supervisor 自身被宿主终止，仍依赖宿主重新拉起（不伪称为 Codex app-server 已实现自动重连）。

## 一、注册落点

| 项 | 值 |
|:--|:--|
| 文件 | `~/.codex/config.toml` |
| 段 | `[mcp_servers.qdr]` |
| 片段 | 见 `mcp.toml.snippet`（占位符与 WorkBuddy 同构：`${PYTHON}` / `${QDR_ROOT}`；默认 `--supervise`） |
| 信任门 | 会话级批准（非交互 `exec` 下工具不暴露） |

### 业务执行体的凭证路径

片段还转发可选变量 `QDR_CREDENTIAL_FILE`。它的值由 Codex 宿主安全配置为一个**凭证文件路径**；Q博士 与技能不保存、打印或把密钥写进 TOML。它只供需要 ERP、CRM、简道云等业务数据的执行体读取。没有该变量时，治理类只读工具仍可用；涉及受保护业务数据的执行体必须返回具名的凭证/授权缺口，不能猜测任何机器盘符。

## 二、为什么 Codex 与 WorkBuddy 用同一份「能力本体」

两者 transport 都是 `mcp-stdio`，**跑的是同一个 `qdr_mcp_server.py`**（一份能力本体），差异只在**注册文件格式**（JSON vs TOML）与**信任门**。⇒ 这正是「**按平台部署、不按平台分叉**」的最小证明：新增平台＝描述符加一行。

## 三、验收

| # | 判据 | 期望 |
|:--:|:--|:--|
| 1 | `python <QDR_ROOT>/scripts/qdr_mcp_server.py --supervise` 本地握手 | `initialize` OK·`tools/list` 按动作合同动态投影 |
| 2 | Codex 侧 `mcp list` / 会话内 `tools/list` | 出现 `qdr.*` 工具 |
| 3 | **回执** | `invocation_receipt.jsonl` 出现 `caller=codex:*`（经 `env QDR_CALLER`） |
| 4 | 监督层故障夹具 | 只终止 `--worker` 子进程，supervisor 自动重拉 worker；同一 stdio 会话随后 `tools/call` 成功 |
| 5 | 代码/动作合同变更 | supervisor 发现定义文件签名变化，重启 worker；不要求使用者重启 Codex |
| 6 | 业务执行体路径透传 | 在宿主安全配置设定 `QDR_CREDENTIAL_FILE` 后，业务执行体仅获得路径并可读取对应授权段；未设置时返回具名拒绝，零路径猜测 |

## 四、hooks.json 的跨 OS 部署边界

hooks.json 是部署模板。九条 command_argv 是唯一的可执行参数源；host_adapter_deploy 按本机 OS 渲染命令并移除该部署字段。Windows 与 POSIX 的落位文件均须通过运行期回执验收，不能只看 JSON 在盘。

bootstrap/install.py 先校验整单哈希，再要求 `--qdr-root` 或 `QDR_ROOT` 指向含九条 hook 脚本的治理者根；缺根或缺脚本返回 3、零写入。具备依赖时按当前 OS 渲染 hooks.json，再落位；仍须用真实宿主回执证明通电。
