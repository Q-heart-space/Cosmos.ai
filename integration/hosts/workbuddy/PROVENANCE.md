# WorkBuddy 公开适配包来源与边界

- 权威源：`host-adapters` 分支 `54fc3a294` 的 `workbuddy/bootstrap/manifest.json`。
- 源清单 SHA-256：`a98b187f9f488b4f74296fca1f97fb02c9b1a30ba3d7506a7057f40c7f4a21e6`；源列 50 件，公开包列 49 件，其中 27 件字节同源、22 件按公开边界派生。
- 源 `marketplaces/my-experts/.codebuddy-plugin/marketplace.json` 属平台管理的参考形态，公开包有意排除；不可把包内其他文件落位视为专家已注册。
- 派生面包括 MCP 本机模板、安装说明、部分专家人格、插件 hook 与 hook 配置。公开 hook 仅保留包内可执行的 `UserPromptSubmit`，使用目标环境的 `python`；源适配器中依赖治理仓脚本的其他事件不随包启用。
- 安装器只核验并放置文件；MCP 模板仍须按目标机器渲染、合并并由宿主授信。人格说明依赖另行安装且获授权的 Q博士能力核。
- 本包尚无真实 WorkBuddy UI 加载、MCP 调用、跨机器或业务系统回执；隔离安装与 hook 自检不证明这些路径通电。

| 路径 | 源 SHA-256 | 公开 SHA-256 |
|:--|:--|:--|
| `mcp.qdr.json` | `85c5a6e1a631ab5dd6c7d26927bce1fd378948067779a31a890728fbf793f6cb` | `a62d8689333ab7c54621cdae995fcb78b34a14f55013a1ba5f8b290b3b877fed` |
| `qdr_mcp_proxy.py` | `fae8e5892ad16606295d556d5746d27f859f1131a5aa468f1bb920bf7e4f361b` | `fae8e5892ad16606295d556d5746d27f859f1131a5aa468f1bb920bf7e4f361b` |
| `README.md` | `9cd177587add6b78ebeb3c514cfc52279d8307ba0193c3e82565aaf481123817` | `fb9931da89e47557f0b73a9a7911517ba46a4f1cab4e5a77ab3e802dc6096996` |
| `marketplaces/my-experts/INSTALL.md` | `6272c5375d1292aa7844699c2799048ee854634016b0946c0870b988f7c0b574` | `99faeb6bd6105b57da96224ceebbcf357918b7d0e99f28d51753f2eddbaf71bd` |
| `marketplaces/qdr-governance/.codebuddy-plugin/marketplace.json` | `722878e334a76aa7aa64bc05be11ab271d527d62b64b72b4672ce117a74ccd22` | `722878e334a76aa7aa64bc05be11ab271d527d62b64b72b4672ce117a74ccd22` |
| `experts/adversarial-audit/.codebuddy-plugin/plugin.json` | `56beb4b4dc31d08053f01e94482bf044f95218e85c3315fac858dabf3a5b7352` | `56beb4b4dc31d08053f01e94482bf044f95218e85c3315fac858dabf3a5b7352` |
| `experts/adversarial-audit/agents/adversarial-audit.md` | `88fa0a3becc64a8011110f9a73c23b13c759aaa8370eb0c4b4c1630366240526` | `83b59f4a3d7b5f2835b3f481da9061b0e824c87aae8f74b661af87400047e3a6` |
| `experts/adversarial-audit/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/adversarial-audit/README.md` | `4f6e7a0565bb52023bf5b93cedafa61db17940ce77f743ac566af3af39c1f50d` | `4f6e7a0565bb52023bf5b93cedafa61db17940ce77f743ac566af3af39c1f50d` |
| `experts/cross-space-realtime-feedback/.codebuddy-plugin/plugin.json` | `6844fd438fc3e6f38048e3cb002cb6836048bb32ab0bf7d08bef771182b8d9fa` | `6844fd438fc3e6f38048e3cb002cb6836048bb32ab0bf7d08bef771182b8d9fa` |
| `experts/cross-space-realtime-feedback/agents/cross-space-realtime-feedback.md` | `d0190c97df31b62c49b235870d02702fdff34e0cec1eb153c918c6ce503bafdd` | `481b1a233b0cf3058f54abf97a6a963463713d3af29ff0c6ea4ce4f568918a00` |
| `experts/cross-space-realtime-feedback/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/decision-expert/.codebuddy-plugin/plugin.json` | `08382bd9af4cb7b60787edec76fc4a1367ac1f258d0fd165da16d54bcc51aaa0` | `08382bd9af4cb7b60787edec76fc4a1367ac1f258d0fd165da16d54bcc51aaa0` |
| `experts/decision-expert/agents/decision-expert.md` | `80c782963c82d2fc57c4608d0f426634dd01109ab49051d16c7bab63ca0a0a37` | `bd4e0b12a7b0b5129df5556df0d13198f5c2484bf9a47d7b09102157839c55b2` |
| `experts/decision-expert/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/expert_lib.meta.json` | `c7f1797284f4e7a4f0fc2d0515ed0e10f16d9f7620d66ab6afd676ab510200a1` | `dbfde06e7674ef45e18e71c0d7c96389cd0d4467cb7e9dfb0f77dd528907004b` |
| `experts/governance-audit-team/.codebuddy-plugin/plugin.json` | `82dd6b7eca0382df556e0ba04863eaaa9d75d05848994e8ba51bcc5a75c651d1` | `82dd6b7eca0382df556e0ba04863eaaa9d75d05848994e8ba51bcc5a75c651d1` |
| `experts/governance-audit-team/agents/governance-audit-team.md` | `2ba8c5def90ff01287035f00125704a83803fbddfe805cae91c70b3e86a28e5f` | `6ab8b5f14255d4372dfdfc66620ef0220928ae7980942827326dc6ef54b3386e` |
| `experts/governance-audit-team/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/governance-audit-team/README.md` | `c85ff5f334e8f68d258621644132002004a7e71223c3ccd31b75f7de536446df` | `c85ff5f334e8f68d258621644132002004a7e71223c3ccd31b75f7de536446df` |
| `experts/governance-deep-audit/.codebuddy-plugin/plugin.json` | `899af6126a397fe37cd89bb23c8072d8223309e0a4e943d51db89ba302264cf8` | `899af6126a397fe37cd89bb23c8072d8223309e0a4e943d51db89ba302264cf8` |
| `experts/governance-deep-audit/agents/governance-deep-audit.md` | `b1a4a220d8f206578dce0e1e389fb2d4332ac532807cd90d5b5cc61a7e003571` | `5a9dc044e192f186caf3daf8903d6b03cd4ec750f778417f825ef5f8608c9fbc` |
| `experts/governance-deep-audit/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/industry-intelligence-sourcebook/.codebuddy-plugin/plugin.json` | `cbb923b45ba720ee7eb87055ef2fdaf29b6bc7074f2d0c12b64e44db0d7b1541` | `cbb923b45ba720ee7eb87055ef2fdaf29b6bc7074f2d0c12b64e44db0d7b1541` |
| `experts/industry-intelligence-sourcebook/agents/industry-intelligence-sourcebook.md` | `7aaa5d5b77301c7358d47a8ba56d7e086f7521945a4745e83d20e69569caf5e1` | `550145857fcf7b4064ed9f082eebdb70e5a5fc1ec5090da78edb7e3c14f4073d` |
| `experts/industry-intelligence-sourcebook/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/qdr-deep-governance-planning/.codebuddy-plugin/plugin.json` | `11de6ece9532cf26c10a860cf23a3a74055a99e9ca66713fca7ee16589d977cf` | `c596ae80a507fb56e802050405cf7653c509aaf5c4e49aea436028f212e700cf` |
| `experts/qdr-deep-governance-planning/agents/qdr-deep-governance-planning.md` | `67e0a4809e006cf3c3d1da8d762c5d866203943756512d6060caecc95cd0b191` | `6c26ac7f34178a0956c520b6f8f6310783e6c28805b3399c06408894c15129ca` |
| `experts/qdr-deep-governance-planning/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/qdr-deep-governance-planning/README.md` | `cefcabd3832047b4dc116314e0790aa2856d3ab1ae6a11049bd6b88ae5be4cc9` | `7f39a82f35be07df2d1fbc87419ed1c95f61c08329b6cb3eef206aacd73ab82a` |
| `experts/qdr-full-chain-audit/.codebuddy-plugin/plugin.json` | `760b228da1c00429d63200c27dab3ca46b46a9d7b3aff24241d2166f9b9a4c04` | `760b228da1c00429d63200c27dab3ca46b46a9d7b3aff24241d2166f9b9a4c04` |
| `experts/qdr-full-chain-audit/agents/qdr-full-chain-audit.md` | `adab283098e7361d5ddf0b5791579c7480309afd1cd122a106218d1b6c6beb7e` | `c425c1d5c9e862b0724017267e2667b036682879bdf2f2501498a90ccc8d5052` |
| `experts/qdr-full-chain-audit/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/qdr-full-chain-audit/README.md` | `dd02339809b8f6afed4f31b28e08f9e22c92d807cceaf10e19a56ba7b7f775d7` | `978a85aebf951e0dc186110e94ba6aa00a2c5c712ef7be174606b76b72df9c82` |
| `experts/qdr-meta-governance-review/.codebuddy-plugin/plugin.json` | `b407dc324a48e5800c58a482da8d2a19646836d61cf7a1766916868e0180ca95` | `b407dc324a48e5800c58a482da8d2a19646836d61cf7a1766916868e0180ca95` |
| `experts/qdr-meta-governance-review/agents/qdr-meta-governance-review.md` | `6cd8296264b157e1e4a06eac5ac835096632b8d2b85c297978cff65aefac07b5` | `241814bc122f5019383d25697df2addb183dad269bc18c3fb6fd5e8e8534ea61` |
| `experts/qdr-meta-governance-review/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/qdr-meta-governance-review/README.md` | `74b5e1d016edb84fc34169a5b4277738564b03b82137235f7e1ff0d9c62fbf78` | `74b5e1d016edb84fc34169a5b4277738564b03b82137235f7e1ff0d9c62fbf78` |
| `experts/README.md` | `bc9afc696390b78d9a9dda53662d5e04381f71287cfcf2526af7d0c7ca94db35` | `ba84f7f3c90aa99f5934767693ddc14084ef89c27a5531e1bc7a3474f904a1ff` |
| `experts/repair-expert/.codebuddy-plugin/plugin.json` | `31f86e5b8d19c32aaacb081aee9b1f3dcef2730977a8602c0805271d21cad2b5` | `31f86e5b8d19c32aaacb081aee9b1f3dcef2730977a8602c0805271d21cad2b5` |
| `experts/repair-expert/agents/.gitkeep` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `experts/repair-expert/agents/repair-expert.md` | `68ffb223f4ff26bc6b48454c8139ace85de16b8a21532ed8cee2c26e33c19513` | `a02fd6451756336ca1d28e68dbfefc0d9b6f4ce2575fc81bf9e39a6af0d73c04` |
| `experts/repair-expert/avatars/expert.png` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` | `adb8f74d1f1ef5af507a34076c96adb1f619ef90a68983b7d26e7d22671c7de0` |
| `experts/repair-expert/README.md` | `4c80f15a2a29f2e3aab3a6ed6fe98da45fbefe3bc9a8e6649867a34a8f21ff85` | `0980138a0be66944f7071968baeae3fdd8ccd182e157b298e39fbe2f9627ae88` |
| `plugins/qdr-intent-route/.codebuddy-plugin/plugin.json` | `82b1573a162899873939dbca207fa02f1e30d9ec25948f3d927711fca713d5e1` | `82b1573a162899873939dbca207fa02f1e30d9ec25948f3d927711fca713d5e1` |
| `plugins/qdr-intent-route/hooks/hooks.json` | `5f2cc6d0ee07f12732aa41bb6d645768cc8ab19dc2e1efb63cfe45bbd353bf1a` | `85704b1e1fd4b425575363e712334ccb7067185f19ce7326b4db6271b9e88cac` |
| `plugins/qdr-intent-route/hooks/userpromptsubmit.py` | `8ffb3b46338f1411920c3f4356ac19b91ee664ebecd3b4b262a996903de3bf91` | `de4a99faaf6b04bef4d52f702fa5dea49b05d269ab3e675ef9a2a5dac68316a6` |
| `plugins/qdr-intent-route/README.md` | `dce4b7743eb4e6576347548d2a5ba850570bbb3507a5d4c32edf87c2259055a0` | `1ef9879f113f763a5973956aefa3b43a06840c0aae316ac087c6a3146c843575` |
| `common/qdr_mcp_host_proxy.py` | `c6bcb989782dc15ee84a8264c5807b44af5e899e689670e9f91f9547dcf9b8e8` | `c6bcb989782dc15ee84a8264c5807b44af5e899e689670e9f91f9547dcf9b8e8` |
