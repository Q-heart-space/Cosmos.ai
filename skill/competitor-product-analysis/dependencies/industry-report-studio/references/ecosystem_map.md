# 技能生态关系图谱（Ecosystem Map v2.1.0）

> 生成：2026-11-03 · 技能生态治理审计（用户第 6 问「全面深挖这个技能和其他技能的关系」）
> 取证方式：`grep -rn "industry-report-studio" ~/$HOST_ROOT/skills` 全库扫描 + `route.py --json` 真跑 +
> 注册表一致性自检实测 + 外部情报 8 项安全门禁蒸馏。
> 🛑 **本文件是「关系」的 SSOT**：改本技能或任一关联技能前先读这里。依据 Q博士 规则（B类）「修改技能后立即扫描所有关联技能」+
> 第一定律「只改一处 = 不传播 = 退化」。

## 一、实测结论（结论先行）

| # | 发现 | 判据来源 | 定性 |
|:--|:--|:--|:--|
| 1 | 全库仅 **3 个文件** 引用 `industry-report-studio`，且**全部是本技能自身**（SKILL.md / scaffold_report.py / orchestration.md） | 全库 grep | 🔴 零反向引用 = 孤儿入口 |
| 2 | `skill_routes.json`（2026-10-24 快照）**无本技能条目**，标题写 70 技能、实际 71 | `--audit` P1 COUNT_MISMATCH | 🔴 路由层不认识本技能 |
| 3 | 触发词 `行业研究报告` 被路由到 `write-report`（ROUTE_DRIFT） | `--audit` P1 | 🔴 触发词冲突 |
| 4 | SSOT 词表 27 词未入路由表，其中 `IPC应用报告`/`五篇体系` 属本技能 | `--audit` P1 VOCAB_GAP | 🟠 新增词漏配 |
| 5 | frontmatter 缺 `task_type`；`| 6 | `FILE_MANIFEST.md` 无本技能条目 | Grep 无匹配 | 🟠 未入册 |
| 7 | `cross_host_skills.json` 无本技能 | Grep 无匹配 | 🟢 **正确**（单宿主未登记·P2 明确"永不报红"） |
| 8 | `critical-absorption-check`（连字符）vs 注册表 `critical-absorption-check`（下划线） | 读 SKILL.md frontmatter `name:` | 🟢 **非缺陷**：frontmatter name = 连字符（SSOT），目录/注册表 = 下划线（SKILL_NAME 适配规则），双命名并存 |

> ⚠️ **对抗审计自我修正**：第 8 项初判为「引用失配」，实读 `critical-absorption-check/SKILL.md` 第 5 行
> `name: critical-absorption-check` 后裁决为**合规双命名**，本技能 `suggests` 写法正确、无需改。
> 复证规则（BY类）：断言「失配」前必须先查证，不能凭字面推断。

## 二、引用层图谱（谁引用谁）

```
                    ┌─────────────── 上游（消费方）───────────────┐
                    │ 用户触发词：行业报告 / 工控机应用报告 / 五篇体系 │
                    │ ⚠️ 实测：零个技能反向引用本技能 = 孤儿入口      │
                    └────────────────────┬───────────────────────┘
                                         ↓
                    ┌────────────────────────────────────────────┐
                    │ industry-report-studio（枝·路由·编排入口）    │
                    │ 产品常量层 × 行业变量层 → 五篇骨架             │
                    └────────────────────┬───────────────────────┘
                                         ↓ suggests（软依赖·12→16）
   ┌──────────┬──────────┬──────────┬──────────┬──────────┬──────────┐
   ↓          ↓          ↓          ↓          ↓          ↓
write-report  iteration  coherence  verify   pdf-builder deliver    ← 生产链（门禁时序）
   ↓          ↓          ↓          ↓          ↓          ↓
product-data-pipeline / 证据校验器 / critical-absorption-check /
competitor-product-analysis / report-desensitize / your project task router           ← 数据·证据·防护链
   ↓
daily-report / industry-intelligence-sourcebook / cross-space-realtime-feedback /
skill-sync                                                              ← 🆕 v2.1.0 补：语义同源 + 注册同步
```

**关键判据**：本技能是**被路由到的入口**，不是路由中间件；`your project task router` 负责把用户话术送到它，
它再把生产任务分派给叶技能。二者不重叠（`route.py` 不改，只重建 `skill_routes.json` 数据面）。

## 三、语义层图谱（同源技能 · 比 suggests 列表更广）

> 用户问「和其他技能的关系」，真正的答案不只在 `suggests`，而在**共享同一套产品/行业本体**的技能。
> 这些技能不调用本技能，但**共用概念定义**，改动时必须交叉检查（规则（B类） 跨项目共用扫描）。

| 技能 | 同源点 | 与本技能的关系 | 同步要求 |
|:--|:--|:--|:--|
| `daily-report` | 「行业适配层按行业注册表选信源/指标/维度，**IPC/工控是首个适配包**」 | **双层参数化同源**（产品=常量、行业=变量） | 🟠 高危：禁止各自建第二套行业注册表；若改行业注册表语义须双向对齐 |
| `product-data-pipeline` | 「8 大品类 → 系列 → 型号」**唯一权威来源**、型号截断/命名规则 | `product_profiles/ipc.md` 三大形态/≥12 规格维度的**产品本体 SSOT** | 🟠 ipc.md 改形态/命名须回查此技能 `category_mapping.md` |
| `industry-intelligence-sourcebook` | 经验证的竞品公司/展会/标准组织/官渠清单，**支持 IPC/海事** | `industry_profiles/*` 数据源层与竞品池的 **L0 取数通道** | 🟠 新增行业 profile 的数据源应优先引用此手册，不重复造清单 |
| `competitor-product-analysis` | 竞品规格查询七步路径、信源分级、spec-cache 180 天、海事/嵌入式 BOX 竞品 | 第二篇竞争格局的**执行体**；含「海事认证环境等级 5M3 vs EN 60721-3-6」 | 🟠 竞品表字段/信源分级须一致 |
| `product-marketing-copy` / `platform-content-copy` | 阿普奇工控机产品规格书 → 文案，**禁编造规格书外参数** | 共用「工控机产品本体」与「数据真实性」纪律 | 🟡 措辞一致性，无硬依赖 |
| `fae-knowledge-base` | 阿普奇工控机故障案例/RMA/FAE | 第三篇客户质量数据的**内部一手源候选**（对应海事简道云 485 条） | 🟡 数据源接入时的候选通道 |
| `critical-absorption-check` / `证据校验器` | 五层吸收门禁 / claim↔receipt 证据链 | `data_validation.md` 五步 SOP 的执行体 | 🟠 SOP 步骤变更须同步引用 |
| `cross-space-realtime-feedback` | 外部情报 8 门禁蒸馏 | 本技能外部情报的**准入通道** | 🟠 新增外部情报须过门禁 |
| `skill-sync` / `your project task router` | 注册表同步 / 词面路由 | **工程全局化的两个开关**（见 §四） | 🟠 改 SKILL.md 后必须跑同步 |

> 🛑 **最大语义风险**：`daily-report` 与本技能都实现了「行业适配层」。若不建立指针，
> 未来极可能演化出两套互不兼容的行业注册表 —— 这是「只改一处=不传播」的典型退化路径。
> 处置：在两侧文档互留指针（本文件即本侧指针），**不合并、不重写对方**。

## 四、注册表 / 路由 / 清单同步状态（2026-11-03 实测）

| 载体 | 位置 | 实测状态 | 修法 |
|:--|:--|:--|:--|
| 技能 frontmatter | `~/$HOST_ROOT/skills/industry-report-studio/SKILL.md` | ❌ 缺 `task_type`、`layer` 越白名单 → ✅ v2.1.0 已修 | 精确改 frontmatter |
| `skill_routes.json` | `~/$HOST_ROOT/skills/your project task router/references/` | ❌ 无条目 · 70↔71 · 27 词漏配 | **由注册表同步器重建**（派生产物禁手改） |
| `FILE_MANIFEST.md` | `constitution/` | ❌ 无条目 | 随同一脚本重建（不手改） |
| `asset_registry.json` | Q博士 governance/data | ❌ 未含第 71 个技能 | 随同一脚本重建 |
| `cross_host_skills.json` | `~/$HOST_ROOT/skills/skill-sync/references/` | 🟢 正确地不含（单宿主） | **不改** |
| `route.py` | your project task router | 🟢 词面路由误判已登记 | **不改代码**，只重建数据面 |
| `space_scope: universal` + `distribute_external: yes` | frontmatter 声明 | ⚠️ 逻辑全局 ≠ 工程全局 | 工程全局 = 上面 4 个载体齐备 |

**工程全局的四条件**（缺一不算全局技能）：
1. 安装在用户级 `~/$HOST_ROOT/skills/` ✅
2. frontmatter `space_scope: universal` + `version` + `task_type` + 白名单内 `layer` ✅（v2.1.0 补齐）
3. 重建技能注册表 / `skill_routes.json` / `FILE_MANIFEST` ✅（本轮执行）
4. `cross_host_skills.json` 登记并 跨宿主分发 ⏸ 待该技能真正在 ≥2 宿主安装后再做（当前单宿主，登记即违规）

## 五、三档同步清单（本轮执行依据）

### 🟥 必须改（P0/P1 · 有机器判据）
| # | 对象 | 动作 |
|:--|:--|:--|
| 1 | `SKILL.md` frontmatter | 补 `| 2 | `skill_routes.json` + `FILE_MANIFEST.md` + `asset_registry` | 跑 全量重建技能注册表 |
| 3 | `references/ecosystem_map.md` | 新建（本文件）—— 补齐零反向引用 |
| 4 | `references/orchestration.md` | 补「生态契约 + 注册表同步步骤」 |
| 5 | `SKILL.md` 正文「与其他技能的关系」 | 由 6 行扩为完整关系表 + 指向本图谱 |

### 🟨 建议改（P2 · 外部情报驱动的能力增强）
| # | 对象 | 动作 |
|:--|:--|:--|
| 6 | `scripts/scaffold_report.py` | 每节注入 `📋 数据需求` 占位（deer-flow 两阶段框架的 Phase 1） |
| 7 | `references/data_validation.md` | 补 TAM/SAM/SOM 自下而上校验、Validation & Normalization 阶段、报告经验回流 |
| 8 | `industry_profiles/semiconductor.md` | 补 IPC 市场规模多口径基线 + 研华 MIPC/CIPC 半导体实证 + 国产竞品 |
| 9 | `product_profiles/ipc.md` | 补模块化紧凑型/边缘 AI 形态 + 回源后竞品池扩展 |

### 🟩 不用改（实测裁决）
| # | 对象 | 理由 |
|:--|:--|:--|
| 10 | `cross_host_skills.json` | P2 CROSSHOST_CALIBER 明确「单宿主未登记 1 · 按 criterion 正确地不登记 · 永不报红」 |
| 11 | `critical-absorption-check` 命名 | frontmatter name（连字符）与目录/注册表（下划线）双命名合规，改了反而破坏 SSOT 适配 |
| 12 | `write-report` / 四个 apq-* 叶技能 / `report-iteration-steward` | 它们是**被调用方**，无反向依赖；本技能只改自身触发词与引用，不动叶技能内部 |
| 13 | `your project task router/route.py` | 词面误判属数据面陈旧，重建 `skill_routes.json` 即可，不改路由代码 |
| 14 | `MEMORY.md`（项目宪法） | 系统提示要求清理，但依规则（CW类）（共享文件禁无锁直写）+ 规则（BZ类）（>15KB 应分层而非就地压缩），须单独代谢窗口执行 → 见审计报告 §七 |

## 六、外部情报对标（工控 / IPC 市场 Skills & Agents · 8 门禁后蒸馏）

> 检索日 2026-11-03 · 只吸收**思路与带来源的数据点**，零代码 / 零依赖 / 零 API key 引入。

| # | 外部技能 / 智能体 | 可借鉴设计 | 落到本技能哪里 |
|:--|:--|:--|:--|
| 1 | `bytedance/deer-flow` · `consulting-analysis` | **两阶段**：Phase 1 只产「章节骨架 + 每章数据需求 + 分析逻辑 + 可视化计划」，Phase 2 数据回填后才出终稿；**Data Authenticity Protocol**（no hallucinated numbers，缺失写 `Data not available`）；GB/T 7714-2015 引用；默认中文 | `scaffold_report.py` 每节注入 `📋 数据需求` 占位；`data_validation.md` 补「缺失即标注」纪律 |
| 2 | ECC `market-research`（xu-xiang / everything-claude-code-zh） | 事实/推断/建议分离、反面证据与下行案例、**Quality Gate**（所有数字有源或标估算、陈旧数据标注）、TAM/SAM/SOM 自上而下 + 自下而上合理性检查、**每个逻辑跳跃显式假设** | `data_validation.md` §六；第一篇市场规模章节 |
| 3 | Stanford `Auto-Empirical-Research-Skills/market-research` | 五力 / HHI·CR4 / PESTLE / 贸易流；5 地理 × 3 深度；**learnings 记忆机制**（framework/parameter/data-source/output/operational/preference 六类 + 置信度 30 天衰减）；只在「行业或地理未定义」时停下问用户 | `data_validation.md` 补「报告经验回流」；`five_chapter_framework.md` 可选分析框架 |
| 4 | `raym26/market-intelligence-skills` | 半导体存储器竞品情报 4 件套：earnings-analysis / **competitor-battle-card**（优势劣势/定位差距/异议处理/win-loss）/ Sankey 收入流 / **last30days**（近 30 天动态监测，Quick 8-12 源 / Deep 50-70 源） | 第二篇竞争格局加 battle-card 与 win/loss 字段；`competitor-product-analysis` 联动 |
| 5 | `Bright-Data-MCP-Claude-Skill-deep-research` | 多阶段采集：query/scope → source discovery → collection → **structured extraction** → **validation & normalization** → synthesis；Quick/Standard/Deep 三档 | `data_validation.md` 五步 SOP 补「结构化抽取 + 归一化」阶段 |
| 6 | `AGI-Super-Team/competitive-intelligence` | 基于 secondary research 产竞品分析 + 差异化话术；明确「输出需领域专家复核」 | 佐证「专家判断层」缺口判断，不新增能力 |

### 外部 IPC 市场实证数据点（⚠️ 二手·须回源后使用）

| 数据 | 来源 | 层级 | 核实状态 |
|:--|:--|:--|:--|
| 2026 中国工业 PC 出货 448.9 万台 / 约 120 亿元；2026-2030 CAGR 13.1%；2030 735.5 万台 | 《2026 工业边缘计算与存储应用产业研究报告》（半导体产业纵横·工博会发布） | L1 | ⚠️ 二手·待回源 |
| 2025 国内 IPC 出货 421 万台；2026-2028 保持 3%-7% 增长；装备制造+半导体+汽车约占 50% | 研华 MIPC/CIPC 产品稿（微信公众号） | L2 | ⚠️ 厂商稿 |
| 全球 IPC USD 6.36B(2026)→11.18B(2036)，CAGR 5.8%；DIN-Rail 占 38.7%；亚太 38.9% | Research Nester | L1 | ⚠️ 待回源 |
| 工业电脑 46.8 亿美元 → 65.67 亿美元(2032) | QYResearch | L1 | ⚠️ 待回源 |
| IDC：2029 中国工业计算机出货 693 万台 | IDC（转引） | L1 | ⚠️ 二手 |
| IEC 62443 认证覆盖率 41%(2023)→67%(2025)；边缘 AI 应用 15.7%→51.2%；本土品牌市占 58%(2025) | 三个皮匠报告 | L2 | ⚠️ 媒体汇总 |

> 🔴 **口径冲突实证（正好演练 SOP Step 2）**：同一「IPC 市场规模」出现 120 亿元人民币 / 46.8 亿美元 /
> 63.6 亿美元 / 421 万台 / 448.9 万台 / 693 万台 等 6 套互不兼容口径（地域、年份、是否含软件、出货量 vs 营收全不同）。
> **禁止混搭**，须并列注明「二选一，不可交叉引用」，且优先 L0 官方口径。

### 半导体 IPC 应用实证（回补 `semiconductor.md`）

| 实证 | 来源 | 用途 |
|:--|:--|:--|
| 研华 MIC-770/780/785（无风扇模块化）+ 图像采集卡/运动控制卡 → 适配**半导体检测、制程设备**；MIC-760 → 手术机器人/AMR；IPC-2/3 → AGV 调度柜；AIMC-200/300 → 多路视觉检测 | 研华 MIPC/CIPC 产品稿 | 应用点位 + 竞品型号级证据 |
| 东土科技 NewPreIC3002C 系列工控机已在**大型半导体企业规模化应用**；华北工控 EPC-3130M-A10 / MITX-6116 进入**半导体检测设备供应链**；华北工控 ATX-6171 面向工业 AI 视觉、支持半导体检测设备集成 | 三个皮匠报告 / 中国工控网 | 国产竞品池补充（第二篇） |
| 研华 WEDA 边缘智能开发者架构 + WISE 平台：统一 x86/ARM 芯片 API、容器化模块对接垂直行业，宣称产品开发周期缩短一半以上 | 中国工控网（研华访谈） | 竞品「平台化生态」维度（差距矩阵新列） |
| 整机层面国产工控机中低端份额 >70%，高端 CPU 国产化率仅 20%-30%；视觉领域工控机占比 2024 >60% | 三个皮匠报告 | 第一篇国产替代/增长驱动 |

## 七、8 项安全门禁裁决（cross-space-realtime-feedback）

| 门禁 | 判定 | 说明 |
|:--|:--|:--|
| License | ✅ | 只引用公开文档思路，未复制代码；ECC/Stanford 为公开可安装技能，MIT/开源 |
| Network | ✅ | 未引入任何抓取/代理/API 调用链（Bright Data **只取工作流思路，不接 MCP**） |
| Secrets | ✅ | 零 API key / token / 凭证引入 |
| Dependencies | ✅ | 零新增 Python 依赖；脚手架仍零依赖 |
| Data Format | ✅ | 外部数据点以 Markdown 表 + 来源/层级/核实状态三列落地，不直接入报告正文 |
| Vendor Lock | ✅ | 不绑定任何外部平台；learnings 机制只借鉴「分类+衰减」思想，自建 Markdown 记录 |
| Code Audit | ✅ | 未引入任何外部脚本；`scaffold_report.py` 仅自研追加占位文本 |
| Migration | ✅ | 新增内容为可删附录/占位，回滚 = 删 `ecosystem_map.md` + 回退 frontmatter，无破坏性迁移 |

## 八、| 改了什么 | 必须检查 | 命令 |
|:--|:--|:--|
| `SKILL.md` frontmatter（触发词/version/layer/task_type） | 注册表 4 载体 + 路由漂移 | `your project sync routine --check --scope user --skills-dir <skills>` → 须 P1=0 |
| 新增/删 `suggests` | `ecosystem_map.md` §二/§三 关系表 | 人工比对 |
| 产品/行业 profile | 语义同源技能（daily-report / product-data-pipeline / sourcebook） | `grep -rn "行业适配\|品类归类" ~/$HOST_ROOT/skills/*/SKILL.md` |
| `scaffold_report.py` | 真跑双注入 + `--preset maritime` 回归 | `python scripts/scaffold_report.py --industry 半导体 --product ipc --profile semiconductor -o /tmp/t.md` |
| 任何外部情报 | 8 门禁 + 七字段回源 | 见 `data_validation.md` |
| 本文件本身 | 是否仍是「关系」的唯一 SSOT | 禁止在其他文件复制本表全文（规则（BZ类） 禁全文复制，只允许单行指针） |


---

## 九、🆕 v2.2.0 消重 / 定位 / 转化补记（2026-11-03）

> 对应用户追问：「本技能是否重复了，深挖；每个技能要有走的定位；外部其他内部如何转化到内部来；不是分析就没有然后了」。
> 本轮**不再只输出分析**，直接落盘 3 份可执行产物 + 改 3 个存量文件。

### 9.1 重复度裁决（读 3 个 SKILL.md 原文后判，不凭描述猜）

| 对照 | 重复度 | 裁决 | 已执行 |
|:--|:--|:--|:--|
| `write-report` | ⚠️ 部分重叠：P2「规划大纲」与 Step 0「生成骨架」同阶段（ROUTE_DRIFT 根因） | **不合并、收窄**：studio = 实例化生成器（产品锚点+双层配置+脚本），write-report = 通用方法论 | 改 `write-report/SKILL.md`：顶部上游指针 + `## 研究流程` 加「已有 studio 骨架则 P2 跳过、直接 P3」+ P2 行标注 |
| `industry-intelligence-sourcebook` | 🔴 **真重复**：`semiconductor.md` §三 / `maritime.md` §五 硬编码 SEMI/WSTS/SIA/BIS 等机构清单，sourcebook 已有 `*_sourcebook.json` | **收敛为指针**：机构级清单 SSOT 归 sourcebook；profile 只留「数据源系统拓扑 + 口径裁决纪律」 | 两个 profile 各加 SSOT 归属声明 |
| `daily-report` | ❌ 不重复（周期运营报告 vs 一次性深度报告），共享「行业注册表」概念 | 定**单一 SSOT** 防两套 | `skill_positioning_map.md` §四 |
| 四个 apq-* 叶技能 / `your project task router` / `report-iteration-steward` | ❌ 不重复 | 不改 | — |

**结论**：本技能不是「又一个写报告的技能」，是「工控机/IPC 在某行业的应用研究报告」的**实例化生成器 + 编排入口**。
独占资产三样：`product_profiles/` + `industry_profiles/` + `scaffold_report.py`。合并 = 毁掉产品锚点架构。

### 9.2 新增产物（本轮真正"有然后"的部分）

| 文件 | 回答哪个追问 | 内容 |
|:--|:--|:--|
| `references/skill_positioning_map.md` | 每个技能要有走的定位 | 18 个技能的生态位表（输入/输出/不做/上下游）+ 三问重复度裁决法 + 行业注册表单一 SSOT 约定 + 8 步行动清单 |
| `references/external_to_internal.md` | 外部如何转化到内部 | 六步转化流水线 + **七字段证据卡模板** + 落位规则表 + 消费方认领映射 + ⚠️→✅ 升格/降级规则 + 8 门禁 + 禁止行为 |
| `research/工控IPC外部情报回源证据卡_v1.0_20261103.md`（业务空间） | 转化不是空话 | **E-IPC-01~13 共 13 张实产证据卡**：6 个外部技能 + 7 类 IPC 市场数据点，逐条带来源/标题/日期/URL/口径/核实状态；含口径冲突裁决表、落位认领表、5 项回源待办 |

### 9.3 三档同步清单增补（v2.2.0）

- 🟥 新增「必须改」：`write-report/SKILL.md` P2 跳过规则（已改）；两个 profile 的 SSOT 归属声明（已改）。
- 🟨 新增「建议改」：`references/learnings.md` 首次写入（§6.4 机制已定义，待首份报告收尾）。
- 🟩 新增「不用改」：`daily-report` 内部不改（只在定位地图约定边界）；`industry-intelligence-sourcebook` 不改（它是 SSOT，被指向即可）。

### 9.4 | 改了什么 | 必须检查 |
|:--|:--|
| 新增/删行业 profile | `skill_positioning_map.md` §四 的行业 ID 是否与 `industry_report_adapters.json` 对齐 |
| 新增外部情报 | `external_to_internal.md` 六步是否走完（成卡 → 门禁 → 落位 → 认领 → 回源），禁止直接进正文 |
| 扩任何技能职责 | 先查 `skill_positioning_map.md` §二 生态位表，输出/输入撞车即判重复 |
| 证据卡状态变更 | 改 ⚠️→✅ 须写回源日期与依据，并同步版本修订记录 |


---

## 十、v2.2.0 后补记：报告技能族关联整改（2026-11-03）

> 回答「所有关于报告的相关技能要有关联，不要自己重新造轮子；全面深挖」。
> **不新建治理文档**，只改已有 frontmatter 与追加已有 references 章节（本技能 `SKILL.md` 主文件未动，版本保持 2.2.0）。

### 10.1 深挖出的 4 个硬发现

| # | 发现 | 证据 |
|:--|:--|:--|
| 1 | 🔴 **幽灵技能 `apq-format-verify`**：`write-report` 把它当硬依赖，但目录不存在 | `ls apq-format-verify` → No such file；`report-verify` triggers 里保留该旧名作别名 |
| 2 | 🔴 **报告技能族普遍用 `depends` 硬依赖互相锁死**（任一缺失即死锁），且把 `references/`、`scripts/*.py` 当依赖 | 13 个技能逐一取证，见 `skill_positioning_map.md` §7.1 |
| 3 | ⚠️ **真重复**：`write-report` Phase 0.3 与 `report-iteration-steward` Step 1.5 是**同一个 V5.3 方法**（三段式内容放置评估） | 两份 SKILL.md 原文对照 |
| 4 | ✅ 两个 `domain-adaptation` **不重复**（通用领域适配 vs 双层产品/行业适配），write-report 版甚至已主动写「复用 sourcebook／规则（BR类） 建前查存量」 | 两文件前 25 行对照 |

### 10.2 `write-report` 去留裁决

**保留 · 不删除 · 收敛回「写」**（v1.0.0-ext → **v1.1.0**）。
理由：它独占 P3 逐章循环 + L1/L2 审稿 + 2 轮硬上限、Patch 修订、单次直出审稿、参数卡文件化、五维校核 + `check-dimensions.md`、子报告规则。
**删了撰写层就空了**：studio 只产骨架、coherence/verify 只做门禁、deliver 只管流水线、steward 只管迭代。
非写职责已剥离：Phase 0.3 → 指向 steward Step 1.5；数据核查 → 证据校验器；P2 大纲 → 已有 studio 骨架时跳过。

### 10.3 关联整改（13 个技能 · 双向 `suggests`）

`depends: []` + 双向 `suggests`，并把原 depends 里的有效技能名**回捞补回**（+10 项，排除 references/ 与 scripts/ 路径）。
完整关联矩阵、反造轮子清单、回滚方案见 **`references/skill_positioning_map.md` §七**；
完整调用链见 **`references/orchestration.md` §报告技能族完整调用链**。

### 10.4 递归闭环自查（本轮真实发生）

首轮批量脚本清空 `depends` 时把 `wecom-push` / `weiling-query` / `jiandaoyun-query` /
`erp-after-sales-dashboard` / `your project task router` / `coherence` / `verify` 等**有效关联一起丢了**（反而减少关联）。
已从 `/tmp/report_skills_backup_20261103/`（Windows 真实路径 `__HOME__/AppData/Local/Temp/report_skills_backup_20261103/`）
回捞补回并二次验证。**改完不算完，回到原点需求（"要有关联"）核对才算闭环。**