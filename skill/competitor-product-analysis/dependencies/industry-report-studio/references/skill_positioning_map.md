# 技能生态定位地图（Skill Positioning Map v1.0）

> 生成：2026-11-03 · 回答「每个技能要有走的定位」+「本技能是否重复了」。
> 判据：读 `write-report` / `daily-report` / `industry-intelligence-sourcebook` 三个 SKILL.md 原文后裁决，不凭描述猜。
> 🛑 本文件定「生态位」；`ecosystem_map.md` 定「关系」；两者都是 SSOT，禁止互相全文复制（规则（BZ类））。

## 一、结论先行：本技能是否重复了

| 对照技能 | 重复度 | 裁决 |
|:--|:--|:--|
| `write-report` | ⚠️ **部分重叠**（P2 规划大纲 vs Step 0 生成骨架，同一阶段） | **不合并、收窄边界**：studio = 实例化生成器（产品锚点+双层配置+脚本），write-report = 通用方法论。已在 write-report P2 加「已有骨架则跳过」 |
| `industry-intelligence-sourcebook` | 🔴 **真重复**（profile 里硬编码 SEMI/WSTS/SIA/BIS 等机构清单，sourcebook 已有 `*_sourcebook.json`） | **已改**：profile 加 SSOT 归属声明，机构清单归 sourcebook，profile 只留「数据源系统拓扑 + 口径裁决纪律」 |
| `daily-report` | ❌ 不重复（周期运营报告 vs 一次性深度报告） | 共享「行业注册表」概念 → 定单一 SSOT（见 §四），防两套 |
| 四个 apq-* 叶技能 / `your project task router` / `report-iteration-steward` | ❌ 不重复 | 被调用方，无职责交叠 |

**一句话**：本技能**不是**又一个写报告的技能，它是「**工控机/IPC 在某行业的应用研究报告」的实例化生成器 + 编排入口**。
它独有的、其他技能都没有的三样东西：① `product_profiles/`（产品常量层）② `industry_profiles/`（行业变量层）③ `scaffold_report.py`（双层注入脚本）。
去掉这三样它才与 `write-report` 重复——所以合并等于毁掉核心架构。

## 二、生态位总表（每个技能一个位置）

| # | 技能 | 生态位（不可替代职责） | 输入 | 输出 | 明确不做 | 上游 → 下游 |
|:--|:--|:--|:--|:--|:--|:--|
| 1 | `your project task router` | 把用户话术**词面路由**到技能 | 自然语言 | 技能名 + score | 不实现业务、不改数据面 | → 2 |
| 2 | **`industry-report-studio`** | **工控机/IPC 应用报告的实例化生成器 + 编排入口** | 产品 ID + 行业 ID + 研究主体 | 产品锚定骨架 MD（五篇/双附录）+ 生产链分派 | ❌ 不写正文 ❌ 不校验 ❌ 不构建 ❌ 不做判断 | 1 → 3,4,6,8,9,10 |
| 3 | `write-report` | **通用撰写方法论**（P1→P4 逐章） | 骨架或研究主题 | 逐章正文 | ❌ 不产骨架（已有 studio 时）❌ 无产品锚点 | 2 → 7 |
| 4 | `report-iteration-steward` | 迭代预检 / 内容放置评估 / 版本三统一 | 变更请求 + 报告 | 放置裁决 + 预检结果 | ❌ 不校对内容/格式 | 2,3 → 5,6 |
| 5 | `report-content-coherence` | **13 项内容自洽**（编号/TOC/交叉引用/数据一致性） | 定稿 MD | PASS/FAIL | ❌ 不碰格式（规则（A类）） | 3,4 → 6 |
| 6 | `report-verify` | **30 项格式校验**（排版/锚点/品牌色） | 定稿 MD | PASS/FAIL | ❌ 不碰内容（规则（A类）） | 5 → 8 |
| 7 | `report-deliver` | **发版流水线**（preflight→coherence→verify→build→推送） | 定稿 MD | PDF + 回执 | ❌ 不单步构建（海事/APQ 强制走此） | 2,3 → 8 |
| 8 | `report-pdf-builder` | 单步 PDF 构建 | MD | PDF | ❌ 不用于海事/APQ 品牌报告 | 6,7 → — |
| 9 | `product-data-pipeline` | 多源数据接入 / 清洗 / **8 大品类·型号命名 SSOT** | 多源数据 | 规范化数据 | ❌ 不写报告结论 | 2 → 3,10 |
| 10 | `competitor-product-analysis` | 竞品规格查询七步 / 信源分级 / spec-cache 180 天 | 竞品名 | 规格表 + 来源 URL | ❌ 不列行业厂商当竞品 | 2,13 → 3 |
| 11 | `证据校验器` | claim ↔ receipt 证据链反查 | 结论 + 证据卡 | VALID/INVALID/UNKNOWN | ❌ 不生成证据 | 12 → 5 |
| 12 | `critical-absorption-check` | 外部信息**五层批判性吸收**门禁 | 外部情报 | 吸收/丢弃裁决 | ❌ 不抓取 | 15 → 13 |
| 13 | `industry-intelligence-sourcebook` | **机构级信源清单 SSOT**（知识型·无触发词·不执行） | 行业 ID | 已验证信源 JSON | ❌ 不搜索/不调 API | 12,15 → 2,10,14 |
| 14 | `daily-report` | **周期运营报告引擎**（日/周/月）+ 行业适配器 | 适配器 ID + 授权数据 | Markdown + 执行收据 | ❌ 不做一次性深度研究报告 | 13 → — |
| 15 | `cross-space-realtime-feedback` | 外部情报 Harvest + **8 项安全门禁** | 外部空间 | 蒸馏思路 | ❌ 不引代码/数据 | → 12 |
| 16 | `report-desensitize` | 脱敏外发 | 报告 | 脱敏版 | ❌ 不改正文逻辑 | 8 → — |
| 17 | `skill-sync` | 注册表同步 / 跨宿主分发 | SKILL.md frontmatter | 4 个派生产物 | ❌ 不手改派生产物 | 2 → — |
| 18 | `industry-research-analyst`（单 Expert·**已建成 v1.0.0**·2026-11-03） | **判断主体**：战略重估 / 双基准线 / 六段结论 | 事实包 | 判断与建议 | ❌ 不产结构、不校对、不做最终裁决 | 2,3 → 5 |

> 🛑 **定位纪律**：任何技能扩职责前先查本表。若两行「输出」相同且「输入」相同 → 判定重复，必须收窄或合并，禁止并存。
>
> 🆕 **形态 ≠ 职责**（2026-11-04 澄清）：本表第 13 行 `industry-intelligence-sourcebook` 的 frontmatter 声明 `expert_form: expert`，
> 但它的职责是**知识库**（存 `*_sourcebook.json` 机构清单），**不是判断主体**。三者的实际分工：
> **studio（纯 Skill）= 搭骨架 + 编排** ｜ **sourcebook（Expert·知识型）= 报「哪家机构可信」** ｜ **analyst（Expert·判断型）= 下判断**。
> 🛑 判「谁是判断主体」不看形态标签，看**输出是不是「判断与选项」**——只有 analyst 输出判断；sourcebook 输出名录，studio 输出骨架。

## 三、重复度裁决矩阵（三问法）

对任意两个疑似重复的技能，依次问：

| 问 | 判据 | 本次结果 |
|:--|:--|:--|
| Q1 输出是否同一阶段同一形态？ | 都是「大纲/骨架 MD」= 疑似 | studio 骨架 MD vs write-report 正文 MD → **不同**，但 P2 阶段重叠 |
| Q2 是否持有对方没有的独占资产？ | 有 → 不合并 | studio 有 `product_profiles/` + `industry_profiles/` + 脚本 → **不合并** |
| Q3 是否存在同一份数据在两处维护？ | 有 → 定 SSOT | SEMI/WSTS/SIA 在 profile 与 sourcebook 两处 → **profile 收敛为指针** |

**处置优先级**：Q3 硬重复（删/改指针）> Q1 阶段重叠（加跳过规则）> Q2 独占资产（保留）。

## 四、行业注册表单一 SSOT 约定（防 daily-report 与 studio 分裂）

| 内容 | SSOT 归属 | 另一侧只能引用 |
|:--|:--|:--|
| 行业 ID / 别名 / 可用信源 / 指标映射 / 缓存新鲜度 / 发布渠道 | `daily-report` → `governance/data/industry_report_adapters.json` | studio 的 `industry_profiles/{id}.md` **用同一行业 ID 命名**，不复制这些字段 |
| 应用点位 / 客户类型 / 行业认证 / 环境要求 / 内部业务系统数据源 / 口径裁决纪律 | studio → `industry_profiles/{id}.md` | daily-report 不复制这些深度研究维度 |
| 机构级信源清单（公司/展会/标准组织/官渠/媒体分层） | `industry-intelligence-sourcebook` → `*_sourcebook.json` | 两侧都只引用行业 ID，不各自维护机构名 |
| 产品形态 / ≥12 规格维度 / 跨行业竞品池 | studio → `product_profiles/{product}.md`（型号命名规则回查 `product-data-pipeline`） | 其他技能不定义产品本体 |

> 🛑 **禁止**：在 `industry_profiles/` 里再写一套「行业别名/信源开关」；在 `industry_report_adapters.json` 里再写「应用点位/认证」。
> 违反即触发 Q博士 第一定律退化（只改一处=不传播）。

## 五、本轮已执行的消重动作（可验证）

| # | 文件 | 改动 |
|:--|:--|:--|
| 1 | `~/$HOST_ROOT/skills/write-report/SKILL.md` | 顶部加上游生成器指针；`## 研究流程` 加「已有 studio 骨架则 **P2 跳过**，直接 P3」+ P2 行标注 |
| 2 | `references/industry_profiles/semiconductor.md` §三 | 加 SSOT 归属声明：机构清单归 sourcebook，本表只留数据源拓扑 + 口径纪律 |
| 3 | `references/industry_profiles/maritime.md` §五 | 同上，声明本表是 V19.1 拓扑实证、不是机构清单 |
| 4 | 本文件 | 新建，定每个技能生态位与三问裁决法 |

## 六、下一步行动清单（带顺序与交付物）

| 步 | 动作 | 交付物 | 前置 |
|:--|:--|:--|:--|
| 1 ✅ | 消重（本轮已完成） | 上表 4 个文件 | — |
| 2 ✅ | 定位地图（本文件） | `skill_positioning_map.md` | — |
| 3 ✅ | 外部→内部转化机制 + 实产证据卡 | `external_to_internal.md` + `research/工控IPC外部情报回源证据卡_v1.0_20261103.md` | — |
| 4 ⏸ | **注册表写盘** | `skill_routes.json` / `FILE_MANIFEST.md` / `asset_registry` 重建 | 需先对齐 SSOT（本地落后 3 提交）→ 用户决策 |
| 5 ⏸ | 把证据卡 ⚠️ 二手源回源升格 | E-IPC-07~13 标 ✅ 后并入 `industry_profiles/semiconductor.md` 正文 | 用户/数据源可得 |
| 6 ⏸ | 建「行业研究分析师」单 Expert | Expert 包 | 判断层主体，专家团暂缓 |
| 7 ⏸ | 半导体内部业务系统数据接口 | 对应海事简道云/卫瓴/配置系统 | 数据层实料 |
| 8 ⏸ | 存量规范缺陷（非本轮范围） | `write-report` 的 `version: 1.0.0-ext` 非 x.y.z、`depends` 非空 | 单独窗口，避免扩大面 |


---

## 七、报告技能族关联契约（v1.1 · 2026-11-03 · 「不要自己重新造轮子」落地）

> 回答「所有关于报告的相关技能要有关联」。**关联不是文档里写一句，是 frontmatter 里机器可读的双向 `suggests`。**

### 7.1 整改前：硬依赖互相锁死 + 幽灵技能

| 技能 | 原 `depends` | 问题 |
|:--|:--|:--|
| `write-report` | `report-content-coherence, apq-format-verify, your project task router, report-iteration-steward, references/check-dimensions.md` | 🔴 含**不存在的幽灵技能 `apq-format-verify`**；把 references 当依赖；任一缺失即死锁 |
| `report-content-coherence` | `references/coherence_check.py, data_source_audit.py, report-verify, your project task router` | 把脚本/references 当依赖 |
| `report-verify` | `report-content-coherence, report-deliver, _report_validator.py, scan_129_channels.py` | 同上 |
| `report-deliver` | `report-content-coherence, report-verify, wecom-push, scripts/preflight_pdf_build.py` | 同上 |
| `report-pdf-builder` / `product-data-pipeline` / `证据校验器` / `report-desensitize` / `industry-intelligence-sourcebook` / `daily-report` / `your project dashboard builder` | 各自含脚本路径 / 数据源技能 | 同类系统性缺陷 |

> **幽灵技能实证**：`ls apq-format-verify` → 目录不存在；`report-verify` 的 triggers 里保留 `apq-format-verify`（旧名/别名）。
> 已统一纠正为 `report-verify`。

### 7.2 整改后：`depends: []` + 双向 `suggests`（13 个技能）

| 技能 | suggests 数 | 新建的双向关联 |
|:--|:--|:--|
| `write-report` | 9 | ↔ studio / steward / coherence / verify / deliver / data-pipeline / claim-evidence / sourcebook / your project task router |
| `report-iteration-steward` | 8 | ↔ write-report / coherence / verify / deliver / studio / your project dashboard builder / 复盘引擎 / your project task router |
| `report-content-coherence` | 6 | ↔ write-report / verify / deliver / studio / claim-evidence / your project task router |
| `report-verify` | 5 | ↔ coherence / deliver / write-report / studio / （幽灵纠正） |
| `report-deliver` | 7 | ↔ coherence / verify / pdf-builder / write-report / report-desensitize / studio / **wecom-push（补回）** |
| `report-pdf-builder` | 3 | ↔ deliver / verify / studio |
| `product-data-pipeline` | 6 | ↔ write-report / studio / competitor / claim-evidence / **erp-after-sales-dashboard / weiling-query（补回）** |
| `证据校验器` | 5 | ↔ write-report / coherence / verify / studio / critical-absorption-check |
| `competitor-product-analysis` | 5 | ↔ studio / sourcebook / data-pipeline / critical-absorption / cross-space-feedback |
| `report-desensitize` | 2 | ↔ deliver / studio |
| `industry-intelligence-sourcebook` | 5 | ↔ competitor / cross-space-feedback / write-report / studio / daily-report |
| `daily-report` | 6 | ↔ sourcebook / studio / **weiling-query / jiandaoyun-query / coherence / verify（补回）** |
| `your project dashboard builder` | 4 | ↔ steward / studio / **coherence / verify（补回）** |

> 🛑 **递归闭环自查**：首轮脚本清空 `depends` 时把 `wecom-push` / `weiling-query` / `jiandaoyun-query` /
> `erp-after-sales-dashboard` / `your project task router` / `coherence` / `verify` 等**有效关联也一起丢了**（反而减少关联）。
> 已从备份回捞原始依赖里的技能名补回（+10 项），排除 references/ 与 scripts/ 路径。**这才是真闭环，不是改完就算。**

### 7.3 反造轮子清单（同一能力只允许一处实现）

| 能力 | 唯一实现方 | 其他技能只能 |
|:--|:--|:--|
| 逐章撰写 / L1-L2 审稿 / Patch 修订 / 五维校核 | `write-report` | 调用 |
| 产品锚定骨架（双层 profile 注入） | `industry-report-studio` | 接收 |
| 内容放置评估（三段式 V5.3） | `report-iteration-steward` Step 1.5 | 引用结论（write-report Phase 0.3 已改为指针） |
| 13 项内容自洽 | `report-content-coherence` | 门禁 |
| 30 项格式校验 | `report-verify` | 门禁 |
| 发版流水线 | `report-deliver` | 调用 |
| 机构级信源清单 | `industry-intelligence-sourcebook` | 引用行业 ID |
| 8 大品类 / 型号命名规则 | `product-data-pipeline` | 回查 |
| 行业注册表（ID/信源/指标） | `daily-report` → `industry_report_adapters.json` | 对齐 |
| 外部情报 8 门禁 | `cross-space-realtime-feedback` | 调用 |

### 7.4 回滚方案

- 备份：`__HOME__/AppData/Local/Temp/report_skills_backup_20261103/`（13 个 SKILL.md 原始副本）。
- 回滚：逐文件 `cp <备份>/<name>.SKILL.md ~/$HOST_ROOT/skills/<name>/SKILL.md`。
- 🛑 注意：备份是**首次脚本运行后**做的，`write-report` 的备份已含 `depends: []`（但正文仍是 v1.0.0 版）；
  完整回滚需同时参考本节 §7.1 记录的原始依赖清单。

### 7.5 与「write-report 去留」裁决的关系

**保留、不删除、收敛回「写」**。理由：删了撰写层就空了 —— studio 只产骨架、coherence/verify 只做门禁、
deliver 只管流水线、steward 只管迭代，**没有任何技能负责"把内容写出来"**。
它的独占资产（P3 逐章循环 + 2 轮硬上限 / Patch 修订 / 单次直出审稿 / 五维校核 / 子报告规则）无法被其他技能替代。
但非写职责已剥离：Phase 0.3 → steward Step 1.5；数据核查 → 证据校验器；P2 大纲 → 已有 studio 骨架时跳过。