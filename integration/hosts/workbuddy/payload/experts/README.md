# WorkBuddy 专家人格

本目录提供 WorkBuddy 专家插件的人格说明、插件元数据和头像。它不包含治理者技能核、业务资料或用户专家注册状态。需要先安装并授权相应 Q博士能力核，再由 WorkBuddy 注册器导入插件。

`payload/bootstrap/install.py` 只核验和放置清单文件。宿主是否加载插件、专家是否出现在当前用户界面、云同步是否覆盖本地文件，均须在目标 WorkBuddy 版本中验证。源适配器的 `marketplaces/my-experts/.codebuddy-plugin/marketplace.json` 是参考形态，公开包不交付它。
