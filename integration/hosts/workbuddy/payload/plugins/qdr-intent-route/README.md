# WorkBuddy 意图路由插件

本插件版本 1.0.3，通过 `UserPromptSubmit` hook 接收用户输入，命中 Q博士触发词时调用已安装治理者中的唯一 `qdr_router.py`，并将路由结果交给宿主。它不复制路由规则或业务决策。

插件由公开包安装到 WorkBuddy 治理 marketplace 的插件目录。安装后需重载宿主并确认该 marketplace 与插件均已启用。hook 从 `QDR_ROOT` 或 `QDR_HOME` 查找治理者；若未配置，则返回“不可用”，不猜测机器目录。

隔离探针：执行 `python hooks/userpromptsubmit.py --self-test`，核验路由注入、未命中静默、缺根降级和 `rc=3` 未判定。该探针不能证明 WorkBuddy 真正加载了插件；真机验收还需宿主侧事件回执和模型侧上下文注入。

公开包只保留 `UserPromptSubmit` 入口；源适配器中依赖治理仓内部脚本的其他事件 hook 不随包启用。命令使用目标环境可找到的 `python`；目标宿主仍须验证解释器解析和 hook 实际通电。
