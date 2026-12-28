# 报告经验回流 learnings（v1.0 · 2026-11-03 首次写入）

> 机制来源：`references/data_validation.md` §6.4（借鉴 Stanford Auto-Empirical 六类记忆 + 置信度衰减）。
> 🛑 只记录**可复用的判断经验**，不记录易腐读数（市场规模/SHA/日期数值），不记录未核实外部数据。
> 每份报告收尾时追加；引用时须在报告写「Prior learning applied: [key]」。

## 记录格式

| 字段 | 说明 |
|:--|:--|
| key | 稳定标识（kebab-case） |
| type | framework / data-source / parameter / output / operational / preference |
| insight | 一句话可复用经验 |
| confidence | 9-10 observed·user-stated ／ 6-8 strong inference ／ 4-5 weak |
| source | observed / user-stated / inferred |
| observed_at | YYYY-MM-DD（observed/inferred 每 30 天 -1；user-stated 不衰减） |

## 首次回流记录（本轮实证）

| key | type | insight | confidence | source | observed_at |
|:--|:--|:--|:--|:--|:--|
| product-is-constant-industry-is-variable | framework | 报告主语必须锚定产品；行业是变量。抽象成「泛行业报告」会丢失竞品池与规格维度，半导体首版实证专属要素全 0 | 10 | user-stated | 2026-11-03 |
| dual-profile-reuse | parameter | 换行业复用 `product_profiles/` 常量层（竞品池/≥12 规格维度），只新增 `industry_profiles/`；换产品才新增产品 profile | 9 | observed | 2026-11-03 |
| scaffold-cannot-produce-depth | framework | 单靠骨架产不出海事报告级深度（269 表/106 链接）；须双层配置包 + 数据管道 + 专家判断层三层齐备 | 10 | observed | 2026-11-03 |
| multi-source-caliber-split | data-source | 多机构市场规模口径必须并列、禁止交叉推算；本轮实证 IPC 市场存在 ≥5 套互不兼容口径 | 9 | observed | 2026-11-03 |
| ghost-skill-hard-depends | operational | 新建技能前必须跑 `preflight_new_skill.py`；`depends: []` + 双向 `suggests` 才不会硬锁死；本轮发现幽灵技能 `apq-format-verify` | 9 | observed | 2026-11-03 |
| derived-artifact-no-hand-edit | operational | 构建脚本产出的 HTML / 人格件 / 注册表是派生产物；修源或修生成器，禁手改（重建即覆盖） | 10 | observed | 2026-11-03 |
| runtime-host-auto-resolve | parameter | 跨机注册表不得写死 `authority_host`；按运行期本机宿主解析（A机 workbuddy / B机 dsh），抗残留 env 误判 | 9 | observed | 2026-11-03 |
| external-intel-degrade | data-source | 外部 ⚠️ 二手数据只进证据卡与背景参考，未回源前不进立项材料；内部一手数据是唯一定量依据 | 10 | user-stated | 2026-11-03 |
| write-report-vs-studio-boundary | framework | `industry-report-studio` 产骨架、`write-report` 写正文；已有骨架时 write-report 的 P2 大纲跳过 | 9 | observed | 2026-11-03 |
| expert-not-skill-judgment | framework | Skill 管流程、单 Expert 管判断；专家团暂缓。判断主体唯一，避免多主体互相稀释 | 9 | user-stated | 2026-11-03 |

## 使用纪律

- 新增记录前先查 key 是否已存在（避免重复）。
- observed/inferred 每 30 天置信度 -1；低于 4 时移入「待复核」而非删除。
- 本文件不复制外部情报原文（只记提炼后的可复用经验），符合 8 门禁「零代码/零数据引入」。