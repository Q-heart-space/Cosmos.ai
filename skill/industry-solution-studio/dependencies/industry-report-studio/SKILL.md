---
name: industry-report-studio
description: |
  「工控机/IPC 在某行业的应用」研究报告生成器 v2.2.3。🛑 产品是常量（当前=工控机/IPC），行业是变量——
  回答「工控机在哪个行业的应用」，不写泛行业报告。方法论源自**某组织的海事工控机研究报告**（V1.0→V19.1，39 版本沉淀·历史来源·🆕 2026-11-09 去组织名，
  实证：竞品全是工控机厂商/第四篇是工控机型号规格/第五篇是工控机认证改造）。
  双层参数化：product_profiles/{ipc}.md（产品常量层·形态/规格/竞品池/认证结构）×
  industry_profiles/{行业}.md（行业变量层·应用场景/客户/认证/数据源）=「{产品} 在 {行业} 的应用研究报告」。
  提供：①产品锚定的五篇框架；②scaffold_report.py 脚手架（--product × --profile 双注入）；③跨系统数据验证 SOP
  （回源逐字吻合·口径拆分·冲突裁决·降级标注·证据链）；④串联 apq-* 技能链。未来扩展其他产品只需新增 product_profile。
  ⚠️ 单靠本技能只产「结构骨架」，内容深度靠产品/行业配置包 + 数据管道 + 专家判断层（「行业研究分析师」Expert 已建成 v1.0.0）。
  🛑 海事/组织品牌报告必须走 report-deliver 全流程（品牌名见组织配置），禁止直调 build 脚本。
  🆕 v2.1.0 补齐技能生态关系图谱（references/ecosystem_map.md）+ 注册表/路由同步 + 外部情报增强（数据需求占位/TAM-SAM-SOM 校验/learnings 回流）。
  🆕 v2.2.0 完成技能消重（write-report P2 跳过 / profile 信源收敛到 sourcebook）+ 技能生态定位地图 + 外部→内部转化机制与 13 张证据卡。
  🆕 v2.2.1 回源判据防假绿：新增 🔶 L0单源 / 🔶 L0企业自述 两档 + 交叉计数按**机构去重**（同机构多版本/多语言/同稿转载均计 1 源）+ 升格规则改**两阶段**（阶段 1 只到 🔶，不得跳 ✅）。
  🆕 v2.2.3 形态≠职责澄清：修正 3 处过时的「行业研究分析师待建」表述（实际 v1.0.0 已建成）+ 生态位表补「三型分工」（studio 纯 Skill 搭骨架 / sourcebook Expert 知识型报信源 / analyst Expert 判断型下判断）+ 判「谁是判断主体」看输出而非形态标签。
  🆕 v2.2.2 新行业适配门禁：①配置包缺失 ⇒ **降级横幅写进产出文件本身**（原来只打终端、不加 --output 则完全丢失 ⇒ 空壳被当成品交付）；②`domain_adaptation.md` §四 把「回源判据」列为**跨行业不变量** + 判据下沉规则（「谁可信」=行业变量·「怎么才算验过」=技能常量）+ 新增行业验收清单。
  触发词：行业报告、工控机应用报告、IPC应用报告、搭报告框架、报告脚手架、生成行业报告、新建行业报告、报告模板生成、五篇体系、行业报告生成器。
  ⚠️ 消歧：裸词「行业研究报告」属通用撰写域（write-report），本技能只用产品锚定窄词，避免 ROUTE_DRIFT。
space_scope: universal
reuse_depth: org-parameterized
scope_axis: business
usage_class: 业务类
trust_level: notification
version: 2.2.3-ext
agent_created: true
distribute_external: yes
depends: []
suggests:
  - write-report
  - report-iteration-steward
  - report-content-coherence
  - report-verify
  - report-pdf-builder
  - report-deliver
  - product-data-pipeline
  - claim-evidence-validation
  - critical-absorption-check
  - competitor-product-analysis
  - report-desensitize
  - your project task router
  - daily-report
  - industry-intelligence-sourcebook
  - cross-space-realtime-feedback
  - skill-sync
triggers:
  - 行业报告
  - 工控机应用报告
  - IPC应用报告
  - 搭报告框架
  - 报告脚手架
  - 生成行业报告
  - 新建行业报告
  - 报告模板生成
  - 五篇体系
  - 行业报告生成器
circuit: ⑦自审
deprecated: false
updated_at: 2026-11-03
---

# 「工控机在某行业的应用」研究报告生成器（industry-report-studio）

## ① 核心定位

> 🧭 **边界指针（2026-12-28）**：本技能只产「研究报告（五篇）＝这行业值不值得进」；「行业解决方案（十章内部决策版 + 对外版）」归 `industry-solution-studio`，本技能不做解决方案，也不复制其实例。
>
> 🛑 **产品是常量，行业是变量**。本技能回答「**工控机/IPC 在哪个行业的应用**」，不写泛行业报告。
> 当前产品锚点 = **工控机 / IPC**（`product_profiles/ipc.md`）；变量 = 行业（海事 / 半导体 / 储能 / …）。
> 未来扩展其他产品，只需新增一个 `product_profiles/{product}.md`，五篇骨架与行业层不动。

**根因（2026-11-03 定位修正）**：v1.x 曾抽象成「泛行业报告生成器」（❌ 历史做法·已废弃）——把产品锚点丢了。
海事报告 v19.1 原文实证：工控机 108 次 / E7 290 次 / Panel PC 57 / Box PC 49；
§6 竞品 14 家**全是工控机厂商**（Hatteland/Kontron/Winmate/Advantech/Moxa…）；
§20 是**三大产品类别定义（Box PC / Display / Panel PC）**；§22-23 是**工控机认证与 E7 改造**。
它从来不是"海事行业报告"，是「**工控机在海事行业的应用研究报告**」。

**第一性原理结构**：

```
product_profile (常量·工控机/IPC)   ← 定义「研究什么产品」
        ×
industry_profile (变量·行业)         ← 定义「产品用在哪个行业」
        =
「{产品} 在 {行业} 的应用研究报告」
```

| 层 | 内容 | 换行业时 | 换产品时 |
|:--|:--|:--|:--|
| 产品常量层 | 形态分类、≥12 规格维度、跨行业竞品池、认证分层结构 | **不动（复用）** | 新增一个 profile |
| 行业变量层 | 应用点位、客户类型、行业认证、环境要求、数据源 | 新增一个 profile | 按产品视角重写 |
| 五篇骨架 | 产品锚定重述（每篇主语带产品） | 不动 | 不动 |

> **复用红利**：第二篇竞品池（研华/控创/研祥…）与第四篇规格维度是**跨行业复用**的——
> 海事、半导体、储能用的是同一批工控机厂商。先把"一个产品 × 多个行业"跑通，再扩产品。

**一句话**：产产品锚定的结构骨架 + 编排生产链；内容深度靠双层配置包 + 数据管道 + 专家判断层。

## ② 整体框架（模式/步骤/环节全貌）

| 层 | 环节 | 产物 | 落地文件 |
|:--|:--|:--|:--|
| **常量层** | 产品本体：形态 / ≥12 规格维度 / 竞品池 / 认证结构 | 附录 A | `references/product_profiles/{product}.md` |
| **变量层** | 行业应用：应用点位 / 客户 / 认证 / 环境 / 数据源 | 附录 P | `references/industry_profiles/{行业}.md` |
| **结构层** | 五篇体系：赛道全景 → 竞争格局 → 客户全景 → 产品对标 → 战略路线 | 产品锚定骨架 | `scripts/scaffold_report.py`（双层注入） |
| **数据层** | 回源 → 口径拆分 → 冲突裁决 → 降级标注 → 证据链 | 可引用事实包 | `references/data_validation.md` |
| **判断层** | 战略重估 / 双基准线 / 六段结论 | 判断与建议 | `industry-research-analyst`（Expert） |
| **生产层** | 撰写 → 内容自洽 → 格式校验 → 构建发版 | 报告终稿 | `references/orchestration.md` |
| **转化层** | 外部情报 → 证据卡 → 门禁 → 落位 → 消费 → 回源升格 | 内部资产 | `references/external_to_internal.md` |

> 🛑 骨架只保证**结构**；内容深度靠双层配置包 + 数据管道 + 专家判断层，三层缺一不可。
> 换行业复用常量层、换产品新增产品 profile，五篇骨架不动（详见 `references/domain_adaptation.md`）。

## 适用场景

| 你说的话 | 模式 | 流程 |
|:--|:--|:--|
| "搭个 XX 行业工控机应用报告框架" | **脚手架** | Step 0 脚手架（--product ipc --profile XX）→ 填充 |
| "写一份工控机在半导体行业的应用报告" | **完整** | Step 0 → write-report 逐章 → coherence → verify → 构建 |
| "把海事资料复用到半导体" | **跨行业复用** | 复用 product_profiles/ipc.md 竞品池/规格 → 新建 industry_profile |
| "未来扩展 XX 产品" | **扩产品** | 新增 product_profiles/{product}.md（模板见 ipc.md §四） |

## ③ 范围映射（触发词 → 执行范围·部分 vs 全部）

| 触发 | 执行范围 | 不做 |
|:--|:--|:--|
| 搭报告框架/报告脚手架 | **仅 Step 0**（生成产品锚定骨架） | 不写正文、不做领域深度 |
| 工控机在 XX 行业的应用报告 | Step 0→5 全链 + 双 profile | 不替代专家判断 |
| 跨系统数据验证/回源/口径冲突 | 仅 `references/data_validation.md` SOP | 不直接改报告数据 |
| 换行业 / 换产品 | 新建对应 profile，复用其余层 | 不推倒五篇骨架 |

> 🛑 **诚实边界（实证·2026-11-03）**：v1.x 只带 `--industry "半导体"` 实跑，
> 半导体专属要素命中全 0 → 只能产空壳。v2.0 加 `--profile semiconductor`（产品锚定）后，
> 制程/晶圆/光刻/EDA/SEMI/WSTS/出口管制/良率/Copy Exactly/洁净室全部命中。
> **结论：单靠骨架产不出海事报告级深度；产品配置包 + 行业配置包 + 数据管道 + 专家判断层缺一不可。**

## 五篇体系（产品锚定内核）

> 完整模板见 `references/five_chapter_framework.md`；产品化重述见 `references/product_profiles/ipc.md` §二。
> 🛑 **每篇主语必须带产品**：不是"{行业}怎么样"，是"**工控机在 {行业} 怎么样**"。

| 篇 | 产品锚定后的核心问题 | 内容要素 |
|:--|:--|:--|
| 第一篇 赛道全景 | **该行业需要多少工控机** | {行业}领域 IPC 市场规模、应用场景、政策认证、趋势 |
| 第二篇 竞争格局 | **谁在做这个行业的工控机** | 工控机厂商总览（跨行业复用）、逐家详析、差距矩阵 |
| 第三篇 客户全景 | **谁买工控机** | 采购 IPC 的设备商/集成商/终端厂、质量数据、交叉诊断 |
| 第四篇 产品对标 | **工控机型号差距在哪** | IPC 型号规格（≥12 项）、行业适配改造、质量全景、痛点 |
| 第五篇 战略路线 | **工控机产品怎么进这个行业** | 产品认证路径、产品化改造、客户攻入、行业展会 |

**编排铁律**：竞品池 = 工控机厂商（国外 → 中国台湾 → 中国大陆）；章用中文数字+顿号，节用阿拉伯数字+点。

## ④ 执行步骤（5 步·含阻断级标记）

```
Step 0: 脚手架生成（本技能核心·双层注入）
  · python scripts/scaffold_report.py --industry "半导体" --subject "<品牌名>" \
        --product ipc --profile semiconductor --output report.md
  · 产出：文件元数据 + 版本修订记录 + 五篇产品锚定骨架 + 附录A(产品常量) + 附录P(行业变量)
      ↓
Step 1: 撰写（@write-report）
  · 逐章以「工控机在 {行业}」为主语填充；每章标注数据来源层级
  · 竞品=工控机厂商（复用 ipc.md 竞品池）；规格表 ≥12 项；须含参考链接+产品实物图
      ↓
Step 2: 迭代（@report-iteration-steward，结构/数据变更时）
  · 预检 → 内容放置评估 → 模块完整性 → 断言
      ↓
Step 3: 内容校验（@report-content-coherence · 13 项）🛑 必须 PASS
      ↓
Step 4: 格式校验（@report-verify · 30 项）🛑 必须 PASS
      ↓
Step 5: 构建/发版（@report-pdf-builder 或 @report-deliver）
  · 海事/组织品牌报告 → 强制走 report-deliver 全流程
  · 脱敏外发 → @report-desensitize
  · 多源数据 → @product-data-pipeline
```

## 🆕 跨系统数据验证（来自海事 V19.1 实证·2026-11-03 补齐）

> 海事报告真实用了 **≥8 类数据源系统**：简道云(485条质量)/卫瓴 CRM(589条跟进)/Get笔记/
> 内部配置系统(15份规格书实采)/央视网+中国水运网/IMO官网+台湾航港局/GVR+Mordor+Intel Market Research/
> CANSI。这不是"标注来源"四个字能覆盖的，是一套**回源—裁决—降级**工程。详见 `references/data_validation.md`。

**五步 SOP（每个数字都要走）**：

| 步 | 动作 | 关联技能 | 海事实证 |
|:--|:--|:--|:--|
| 1 回源 | 关键数字回查 L0 权威源，逐字比对 | `@critical-absorption-check`(L1/L2/L4) | 12万艘→8.93万艘（央视网/中国水运网）；USD 11→16.3亿与 Intel Market Research 逐字吻合 |
| 2 口径拆分 | 多机构口径混搭 → 并列注明，禁止交叉引用 | `@product-data-pipeline` | GVR 基数+Mordor 终值/CAGR 混搭→两套口径并列 |
| 3 冲突裁决 | 删与本报告其他章节矛盾的推算 | `@report-content-coherence` #5/#6 | 删「每艘≥1台」推算（与 §4.3「内河货船 0-1 台」矛盾） |
| 4 降级标注 | 无权威源 → 显式标注「⚠️无权威源·待核实，不作立项依据」 | `@claim-evidence-validation` | 中国 CAGR 9.2%、年造船 1500+ 艘 |
| 5 证据链 | 每条数据留来源+日期+层级，交叉验证 ≥2 源 | `@report-verify` fact-check.md | 波粒航海官方发布 + 多家媒体交叉验证 |

**关联技能应用矩阵**：

| 环节 | 主技能 | 辅技能 |
|:--|:--|:--|
| 多源数据接入/清洗 | `product-data-pipeline` | `channel-analysis` |
| 外部情报可信度 | `critical-absorption-check`(五层) | `cross-space-realtime-feedback`(Harvest) |
| 事实↔结论证据链 | `claim-evidence-validation` | `report-content-coherence` #9/#10/#11 |
| 竞品数据 L0 优先 | `competitor-product-analysis` | 规则（AB类） |
| 定稿门禁 | `report-content-coherence` → `report-verify` | `report-deliver` |

## ⑤ 核心判据表（能不能产「类似海事报告」的 XX 行业工控机应用报告）

| 能力层 | 海事报告实证 | 当前技能 v2.2 | 缺口解法 |
|:--|:--|:--|:--|
| **产品锚点** | 主语=工控机（108次）/竞品=工控机厂商/第四篇=IPC 型号 | ✅ `product_profiles/ipc.md` | 换产品时新增 profile |
| 结构层 | 五篇/26章 | ✅ 5篇/15章/45节 | 双 profile 扩展章节 |
| 产品维度 | 三大形态/≥12 规格项/五位一体卖点 | ✅ ipc.md §一 | — |
| 行业框架 | 应用点位/客户类型/认证/环境/数据源 | ✅ `semiconductor.md` v2.0 | 换行业新增 profile |
| 内容深度 | 269表/106链接/13图/485条质量数据 | ❌ 0（需实采） | `product-data-pipeline` + 数据源接入 |
| 数据验证 | 回源/口径拆分/冲突裁决/降级标注 | ✅ `data_validation.md` SOP | 关联技能执行 |
| 判断层 | 战略重估/双基准线/六段结论 | ✅ 已建成 v1.0.0 | industry-research-analyst（专家·外部调用） |
| 生产链 | 校验→PDF→发版 | ✅ 已串联 | — |

> **决断**：半导体 IPC 应用报告要达标，缺的**不是更多技能，是"专家判断层 + 跨系统数据接入"**。
> 产品/行业配置包已补齐（v2.0）。技能是流程引擎，专家是判断主体，数据管道是内容来源——三层缺一不可。专家团暂不需要。

## 脚手架脚本用法（双层注入）

```bash
# 🛑 标准用法：产品常量 × 行业变量（工控机在半导体的应用）
python scripts/scaffold_report.py --industry "半导体" --subject "<品牌名>" \
    --product ipc --profile semiconductor --output semi_ipc.md

# 同一产品换行业（竞品池/规格维度复用）
python scripts/scaffold_report.py --industry "储能" --subject "<品牌名>" \
    --product ipc --profile energy_storage --output ess_ipc.md

# 未来扩产品：--product {新产品}（需先建 product_profiles/{product}.md）
# 打印到 stdout（不落盘）
python scripts/scaffold_report.py --industry "工业机器人" --product ipc
```

参数：`--industry`(行业) `--subject`(研究主体) `--product`(产品配置包名·默认 ipc)
`--profile`(行业配置包名，如 semiconductor) `--author` `--secret` `--file-id`
`--output/-o`(输出路径) `--preset`(maritime 预设·兼容旧用法)

> 🛑 `--product` 与 `--profile` 缺任一时诚实降级并提示（不臆造内容）。
> 两个配置包分别注入骨架「附录 A·产品常量层」「附录 P·行业变量层」。

## ⑥ 详细参考指针（🔗 每个文件对应一个详细主题）

| 文件 | 用途 | 何时读取 |
|:--|:--|:--|
| `scripts/scaffold_report.py` | 脚手架生成器 v2.2.2（--product × --profile 双注入·每节注入数据需求占位·🆕 配置包缺失 ⇒ **降级横幅写进产出文件**·正负例 4/4） | Step 0 每次 |
| `references/product_profiles/ipc.md` | 🆕 **产品常量层**（工控机形态/≥12规格/竞品池/认证结构/扩产品模板） | 每次·产品锚点 |
| `references/industry_profiles/semiconductor.md` | 🆕 **行业变量层**（工控机在半导体的应用点位/客户/认证/数据源） | 半导体报告 |
| `references/five_chapter_framework.md` | 五篇体系详细模板（产品锚定版·每篇章节要素+交付标准） | 设计结构时 |
| `references/domain_adaptation.md` | 新行业/新产品适配指南（双层参数化 + 🆕 §四 **跨行业不变量 7 条**（含回源判据）+ §4.1 判据下沉规则 + §4.2 新增行业验收清单） | 新领域首份报告 |
| `references/orchestration.md` | apq-* 技能链编排详解+门禁时序 | 编排/排错时 |
| `references/quality_checklist.md` | 24 项质量清单（映射五篇+门禁） | 验收时 |
| `references/data_validation.md` | 跨系统数据验证 SOP（回源/口径拆分/冲突裁决/降级/证据链 + v2.1 外部情报增强 6 项） | 任何关键数字入报告前 |
| `references/ecosystem_map.md` | 🆕 **技能生态关系图谱 SSOT**（引用层/语义层/注册表状态/三档同步清单/外部情报对标/8 门禁） | 改本技能或任一关联技能前 |
| `references/skill_positioning_map.md` | 🆕 **技能生态定位地图**（每个技能生态位/输入/输出/不做/上下游 + 三问重复度裁决法 + 行业注册表单一 SSOT） | 判定重复 / 扩职责前 |
| `references/external_to_internal.md` | 🆕 **外部→内部转化机制**（六步流水线 + 七字段证据卡模板 + 落位规则 + 消费方认领 + **两阶段升格** + 🔶L0单源/🔶L0企业自述两档 + 交叉计数按机构去重）；13 张实产证据卡（含 2026-11-04 第二轮回源）见业务空间 `research/工控IPC外部情报回源证据卡_v1.0_20261103.md` §七 | 任何外部情报入报告前 |
| `references/learnings.md` | 🆕 **报告经验回流**（六类记忆 + 置信度衰减·10 条首次实证记录） | 每份报告收尾 / 复用经验前 |
| 业务空间 `research/半导体IPC应用报告_骨架V1.0_20261103.md` | 🆕 **实产样例**（5 篇/30 章/45 节 + 附录 A/P + 外部情报转化落点索引） | 半导体报告启动 / 验收对照 |

## 与其他技能的关系（防重复/防冲突）

> 🔗 **完整关系图谱见 `references/ecosystem_map.md`（关系 SSOT）**：含引用层/语义层/注册表状态/
> 三档同步清单/外部情报对标/8 项安全门禁。本表只放编排主链。

### 调用层（生产链·软依赖 `suggests`）

| 技能 | 关系 | 本技能是否替代 |
|:--|:--|:--|
| `your project task router` | **上游**——把用户话术路由到本技能 | ❌ 不改 route.py，只重建 skill_routes.json |
| `write-report` | 调用——逐章撰写方法论 | ❌ 不替代，路由过去 |
| `report-iteration-steward` | 调用——迭代预检/放置评估 | ❌ 不替代，路由过去 |
| `report-content-coherence` | 调用——13 项内容自洽 | ❌ 不替代，门禁 |
| `report-verify` | 调用——30 项格式校验 | ❌ 不替代，门禁 |
| `report-pdf-builder` / `report-deliver` | 调用——构建/发版 | ❌ 不替代，门禁 |
| `product-data-pipeline` / `claim-evidence-validation` / `critical-absorption-check` / `competitor-product-analysis` | 调用——数据/证据/吸收/竞品（见 data_validation.md 五步 SOP） | ❌ 不替代 |
| `report-desensitize` | 调用——脱敏外发 | ❌ 不替代 |
| `cross-space-realtime-feedback` / `skill-sync` | 调用——外部情报 8 门禁 / 注册表同步 | ❌ 不替代 |

### 🆕 语义同源层（不调用，但共用产品/行业本体 · 改动须交叉检查）

| 技能 | 同源点 | 同步要求 |
|:--|:--|:--|
| `daily-report` | 「行业适配层按行业注册表选信源/指标/维度，IPC/工控是首个适配包」= 双层参数化同源 | 🟠 禁止各建第二套行业注册表 |
| `product-data-pipeline` | 8 大品类/型号命名/截断规则 = 产品本体 SSOT | 🟠 ipc.md 改形态须回查 category_mapping.md |
| `industry-intelligence-sourcebook` | IPC/海事情报源清单 = 数据源层 L0 取数通道 | 🟠 新增行业 profile 优先引用，不重复造清单 |
| `product-marketing-copy` / `platform-content-copy` / `fae-knowledge-base` | 共用工控机产品本体与「不编造规格」纪律 | 🟡 措辞一致性 |
| `industry-research-analyst`（单 Expert·**已建成 v1.0.0**·analytical 非裁决） | 提供判断主体（战略重估/双基准线/六段结论） | 互补层，非替代；专家团暂缓 |

### 三档同步裁决（2026-11-03 实测）

- 🟥 **必须改**：本技能 frontmatter（缺 `task_type`、`layer` 越白名单）`/ skill_routes.json` + `FILE_MANIFEST.md` + `asset_registry`（跑 sync 重建）/ 关系图谱 / orchestration 生态契约。
- 🟨 **建议改**：脚手架数据需求占位 / data_validation 增强 / semiconductor 与 ipc 外部实证回补。
- 🟩 **不用改**：`cross_host_skills.json`（单宿主正确不登记）/ `critical-absorption-check` 命名（frontmatter 连字符 + 注册表下划线双命名合规）/ 四个 apq-* 叶技能 / `route.py` 代码。

## 🆕 防重复边界（v2.2.0 · 2026-11-03 消重裁决）

> 完整定位地图见 `references/skill_positioning_map.md`（每个技能一个生态位 + 三问裁决法）；
> 外部→内部转化见 `references/external_to_internal.md`。

| 疑似重复技能 | 裁决 | 已执行动作 |
|:--|:--|:--|
| `write-report` | ⚠️ 阶段重叠（P2 规划大纲 vs Step 0 生成骨架）→ **不合并、收窄边界** | 已在 `write-report/SKILL.md` 加「已有 studio 骨架则 **P2 跳过**、直接 P3」+ 顶部上游生成器指针 |
| `industry-intelligence-sourcebook` | 🔴 机构清单真重复 → **收敛为指针** | `semiconductor.md` §三 / `maritime.md` §五 加 SSOT 归属声明；机构级清单归 sourcebook `*_sourcebook.json` |
| `daily-report` | ❌ 不重复（周期运营报告 vs 一次性深度报告），但共享「行业注册表」 | `skill_positioning_map.md` §四 定单一 SSOT：行业 ID/信源/指标归 `industry_report_adapters.json`，应用点位/认证归 `industry_profiles/` |
| 四个 apq-* 叶技能 / `your project task router` / `report-iteration-steward` | ❌ 不重复（被调用方） | 不改 |

**本技能不可替代的三样资产**：`product_profiles/`（产品常量层）、`industry_profiles/`（行业变量层）、
`scaffold_report.py`（双层注入脚本）。去掉它们才与 `write-report` 重复 —— **合并等于毁掉产品锚点架构**。

## 禁止行为

| ❌ | ✅ |
|:--|:--|
| **写成泛行业报告，工控机只是配角** | 每篇主语带产品：「工控机在 {行业} 的…」 |
| 换行业就重造竞品池/规格维度 | 复用 `product_profiles/ipc.md` 常量层 |
| 竞品列行业厂商（ASML/台积电） | 竞品列**做工控机的厂商**（研华/控创/研祥） |
| 跳过脚手架直接写正文 | Step 0 先生成产品锚定骨架 |
| 只建本技能不接 apq-* 链 | 必须路由到 coherence/verify/deliver 门禁 |
| 海事报告直调 build 脚本 | 走 report-deliver 全流程 |
| 把领域内容写死进骨架 | 骨架仅占位，双层 profile 独立注入 |

## 🛑 | 修改了什么 | 必须检查 | 检查方法 |
|:--|:--|:--|
| **内容/流程** | frontmatter `description` 是否准确？ | 重读 description，对比触发词覆盖（行业报告/脚手架/五篇体系）与依赖引用 |
| **触发词** | 是否与 write-report（写报告）产生歧义？ | `grep -rn "行业报告\|写报告" ~/$HOST_ROOT/skills/*/SKILL.md` |
| **版本号** | description 版本号须与 frontmatter `version` 一致（当前 2.2.3-ext·消重/定位/转化/回源判据防假绿/新行业适配门禁/形态职责澄清） | 主版本+1=能力/定位变更，次版本+1=描述调整 |
| **产品锚点** | 双层 profile 是否齐全且主语带产品？ | `grep -c "工控机" references/product_profiles/ipc.md` + 五篇表格主语检查 |
| **@引用** | 各叶技能引用方法仍有效？ | 读被引用技能触发词表 |
| **scripts/** | scaffold_report.py 改动 → 必须重跑真跑通（双 profile + exit 0） | `python scripts/scaffold_report.py --industry 半导体 --product ipc --profile semiconductor -o /tmp/t.md` |
| **cross-ref 消费方** | 谁消费本技能？ | `grep -rn "industry-report-studio" ~/$HOST_ROOT/skills/*/SKILL.md` |
| **外部情报转化** | 是否成卡 / 落位 / 认领 / 回源？ | `references/external_to_internal.md` 六步 + 业务空间 `research/` 证据卡 |

## 盲区与自审（反模式#45）

- 盲区声明：骨架仅保证结构，不保证领域内容质量；门禁依赖下游技能，下游变更须同步；专家判断层（industry-research-analyst v1.0.0 已建成）由外部调用；缺事实包时复杂行业首份报告可能欠深度。
- 自审：industry-report-studio 的方法边界若失效，登记反模式门禁映射表 + 更新本段落。