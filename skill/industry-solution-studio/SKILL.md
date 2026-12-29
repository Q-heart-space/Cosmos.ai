---
name: industry-solution-studio
description: |
  「工控机/IPC 在某行业的行业解决方案」生产器（第十章版）。🛑 产品是常量、行业是变量，回答「这台客户设备的工位怎么配、怎么验证、怎么报价、对外怎么讲」——
  产出=内部决策与工程版（十章）+ 对外售前版（按九章骨架重编）；**不写研究报告**（"这行业值不值得进/五篇报告"走 industry-report-studio）。
  三种模式：M1 全新建 / M2 修订已有方案（只改一章/一个工位）/ M3 内部版重编为对外售前版。
  资产来自业务空间「行业推演」：工程评审提示词 + 十章骨架 + 规则库 R1-R177 + 判据表 + content_audit 29 项 + gate 四层门禁 + derive_external 脱敏派生；
  配置驱动加行业（references/configs/industries/<id>.yaml + references/configs/lexicon.yaml，已内置 semiconductor/maritime/laser/photovoltaic）。
  能力边界：只做解决方案生产与自检；不产研究报告、不替代通用撰写、不取 ERP/CRM 数据（需授权由其它技能取）、不对外公开发布。
  触发词：行业解决方案、解决方案评审、内部决策版、对外售前版、工位选型、方案修订、对外版派生、解决方案自检、方案骨架、十章方案。
space_scope: universal
reuse_depth: org-parameterized
scope_axis: business
layer: 叶·行业方案
usage_class: 业务类
trust_level: notification
task_type: 行业解决方案生产
version: 1.0.2-ext
agent_created: true
distribute_external: yes
publish_face: public
depends: []
suggests:
  - industry-report-studio
  - industry-research-analyst
  - report-content-coherence
  - report-verify
  - report-desensitize
  - competitor-product-analysis
  - mermaid-block-diagram
  - industry-intelligence-sourcebook
triggers:
  - 行业解决方案
  - 解决方案评审
  - 内部决策版
  - 对外售前版
  - 工位选型
  - 方案修订
  - 对外版派生
  - 解决方案自检
  - 方案骨架
  - 十章方案
circuit: ⑦自审
deprecated: false
updated_at: 2026-12-28
---

# 行业解决方案生产器（industry-solution-studio）

## ⓪ 运行前提（先确认，再动手）

| 项 | 要求 | 缺了会怎样 |
|:--|:--|:--|
| Python | 3.8+；Windows 用 `python -X utf8` 调用 | 脚本跑不起来 |
| PyYAML | `pip install pyyaml`（读 `references/configs/*.yaml` 必需） | **29 项里的 A30（跨行业词）会显式报 FAIL**——配置没加载，检查不算做过 |
| 终端编码 | UTF-8（Windows 终端如非 UTF-8，加 `-X utf8`） | 中文乱码、读文件报错 |
| 外部技能（可选） | `report-content-coherence` / `report-verify` 装了才跑 L2/L3 | 未装 → 显式 `SKIP`（不等于通过） |

## ① 核心定位

> **一句话**：产品是常量、行业是变量；输出「**IPC 在 X 行业的解决方案**」——内部决策与工程版（十章），并按需派生对外售前版。
> 与 `industry-report-studio` 的分工：**报告回答「这行业值不值得进」，本技能回答「这单怎么配、怎么证明」**。

| 做 | 不做（转谁） |
|:--|:--|
| 内部决策版（十章：概览/场景配置/架构选型/合规/联合验证/交付维护/项目沟通/竞争对照/证据/推进复盘） | ❌ 行业研究报告五篇、进入顺序、市场格局判断 → `industry-report-studio` + `industry-research-analyst` |
| 修订已有方案（沿原路径、只动指定章/工位） | ❌ 通用文章撰写、排版发版 → `write-report` / `report-deliver` |
| 内部版 → 对外版（按对外口径**重编**为独立售前版：脱敏 + 重编号 + 重建目录） | ❌ 拉 ERP/CRM/简道云数据 → `weiling-query` / `erp-after-sales-dashboard` / `jiandaoyun-query` |
| 29 项内容自检 + 四层门禁回执 | ❌ 对外公开发布 → `qdr-external-publish` / `publish_external.py` |

## ② 三种模式（先判模式，再动手）

| 模式 | 何时用 | 动作 | 产物 |
|:--|:--|:--|:--|
| **M1 全新建** | 全新行业/全新客户，无主稿 | 读 `references/instruction.md` → 按 `references/skeleton.md` 十章骨架建主稿 → 按 `references/rules.md` + `references/criteria.md` 自查 → 跑 `scripts/gate.py` | `<行业>/阿普奇IPC<行业>行业解决方案_内部版_vX.Y_<日期>.md` |
| **M2 修订已有** | 改一章、一个工位、一组配置或补证据 | **沿用原文件路径**合并改动，不另建平行稿；只重跑相关检查 | 改后的同一份内部版 + 复核表（原文位置/问题/证据/修订位置/待确认） |
| **M3 对外版** | 内部版定稿后要见客户/售前初筛 | 对外版是**独立售前版**（讲解/初筛/验收协商口径，体量约为内部版 1/3），按 `references/skeleton_external.md` 九章骨架**重编**并逐项脱敏 → 跑 `content_audit --edition external` → `gate.py`。⚠️ `derive_external.py` 仅适配 v2.1 六篇结构（v3.5 实测：删除章节 0 个、头部仍为内部版·**不要用**） | `…_对外版_vX.Y_<日期>.md` |

> 🛑 对外版**只能**由内部版派生（单源维护），不得两套手工同步；内部含客户名/价格/问题单的稿件不得整册外发。

## ③ 执行五步（可复制）

```bash
# Step 1 读指令与骨架（M1/M2 必做）
#   references/instruction.md（工程评审与修订提示词）
#   references/skeleton.md（十章骨架模板 + 十二项查漏）

# Step 2 内容自检（29 项；行业由文档 detect 自动识别，缺配置时用 --industry 显式指定）
python -X utf8 scripts/content_audit.py <文档.md>
python -X utf8 scripts/content_audit.py <文档.md> --industry laser --edition internal

# Step 3 一键四层门禁（L1 内容 29 项必跑；L2/L3 为可选外部技能，未安装显式 SKIP 不阻断）
python -X utf8 scripts/gate.py <文档.md>

# Step 4 规则/问题入库（发现新问题时；去重三问）
python -X utf8 scripts/rule_intake.py "<候选规则一句话>"

# Step 5 对外版（M3）：按 references/skeleton_external.md 九章骨架「重编」+ 逐项脱敏核对，
#   产出后再跑 content_audit --edition external 与 gate.py
#   ⚠️ 不要用 scripts/derive_external.py 处理十章内部版（仅兼容早期六篇结构）
```

**门禁口径**：`gate.py` 输出 `✅ 放行` 才算完成；29 项只覆盖形式（编号/脱敏/格式/术语/TOC），**不覆盖数字真实性、论证逻辑、客户是否接受**——PASS 不等于可发布。

## ④ 技能内资产（路径对照）

| 技能内 | 内容 | 来源（Q博士 行业推演源资产·不随包） |
|:--|:--|:--|
| `references/instruction.md` | 工程评审与修订提示词（ConOps/ICD/FMEA/RTM/三岗穿行） | 工程评审提示词（源资产） |
| `references/skeleton.md` | 内部版十章骨架 + 十二项查漏 | 新行业方案骨架模板（源资产） |
| `references/skeleton_external.md` | 对外版九章骨架 + 脱敏 8 项核对（M3 用） | 本技能新增（据对外版 v3.4 结构提炼） |
| `references/rules.md` | 行业解决方案生产手册（规则库 R1-R177） | 行业解决方案生产手册（源资产） |
| `references/criteria.md` | 判据构造法（模型逐条判） | 判据构造法（源资产） |
| `references/iteration.md` | 规则迭代闭环（十步/记录表） | 规则迭代闭环（源资产） |
| `scripts/content_audit.py` | 29 项内容审计（配置驱动；`--self-test`） | 内容审计器（源资产） |
| `scripts/gate.py` | 四层门禁编排（解析式寻外部门禁；`--self-test`） | 一键门禁（源资产） |
| `scripts/derive_external.py` | 仅 v2.1 六篇结构兼容的旧派生器（**M3 不用**） | 派生脚本（源资产） |
| `scripts/rule_intake.py` | 候选规则去重 | 规则入口（源资产） |
| `references/configs/industries/*.yaml` | 行业配置（semiconductor/maritime/laser/photovoltaic） | 行业配置（源资产＋laser 新增） |
| `references/configs/lexicon.yaml` | 行业禁入词库 + 族 | 词库（源资产） |

**加新行业**：复制 `references/configs/industries/_template.yaml` → 改 6 字段（id/name/family/detect/required/terms）→ 在 `references/configs/lexicon.yaml` 加一组 strong 词并加入对应族；**不改代码**。跑 `python -X utf8 scripts/content_audit.py --self-test` 验证正负控。

## ⑤ 关联技能（调用关系）

- 上游/分工：`industry-report-studio`（研究报告五篇，值不值得进）；本技能不复制其产品/行业 profile，只共用行业 ID。
- 判断层：`industry-research-analyst`（进入顺序 / 停止条件 / 判断与选项）；证据分级可用 `claim-evidence-validation`。
- 门禁（可选外部）：`report-content-coherence`（13 项，机器装了才跑）；`report-verify`（30 项，装了才跑）。
- 其他：`competitor-product-analysis`（竞品对标）、`industry-intelligence-sourcebook`（信源清单）、`report-desensitize`（脱敏）、`mermaid-block-diagram`（图源）。

## ⑥ 验收自检

```bash
python -X utf8 scripts/content_audit.py --self-test   # 配置识别正控 3 + 负控 1
python -X utf8 scripts/gate.py --self-test            # L1 自检 + 外部门禁探测
python -X utf8 scripts/content_audit.py <样例方案.md> # 期望: 29 PASS / 0 FAIL / 0 WARN
```

## 迭代记录

| 版本 | 日期 | 变更 |
|:--|:--|:--|
| 1.0.0 | 2026-12-28 | 首建：整合行业推演 5 份提示词/骨架/规则/判据 + content_audit/gate/derive_external/rule_intake + 行业配置（新增 laser.yaml 与 lexicon.laser）；content_audit 默认识别改配置优先；gate 去本机硬编码并支持外部门禁 SKIP；脚本补标准头与自检 |
| 1.0.1 | 2026-12-28 | 补运行前提（Python/PyYAML/编码）；缺 PyYAML 时 A30 显式 FAIL（不再静默 PASS）；M3 统一为「按 skeleton_external.md 九章骨架重编」并移除误导性 derive_external 调用；新增 references/skeleton_external.md；资产表与盲区说明同步 |
| 1.0.2 | 2026-12-29 | gate.py v2.2：外部技能探测增「插件安装态」（`<home>/<宿主目录>/plugins/cache/<市场>/<插件>/<版本>/skills/`，及 .codebuddy/.claude 同构），coherence 与 verify 可分布在两个不同目录 |

## 能力边界（Limitations）

- 本技能只做**解决方案生产与自检**：不生成研究报告、不做数据采集（ERP/CRM/简道云需外部技能与授权）、不发布。
- 29 项检查仅覆盖形式问题；数字真实性、论证逻辑、客户接受度**必须人工/模型按 `references/criteria.md` 判**。
- 无一手数据（零成交/零客诉/零实测）时只能给定性判断 + 数据缺口清单，不得给定量结论（R51/规则「无一手数据不得给定量」）。
- 对外版不做自动派生（`derive_external.py` 仅兼容早期六篇结构）：由人工/AI 按 `references/skeleton_external.md` 九章骨架重编，逐项过脱敏 8 条，再跑 `content_audit --edition external` + `gate.py`。

## 盲区与自审

- **失效场景 1（误判行业）**：新行业未在 `references/configs/industries/` 配置 → 文档检测返回 None，`content_audit` 退化为文件名兜底（默认 semiconductor）；误判会漏掉该行业专属检查。自审：新行业先加 yaml 再跑 `--self-test`。
- **失效场景 2（脱敏漏项）**：对外版重编靠人工按脱敏 8 条核对，新客户名/新销售名可能漏网；自审：重编后 grep 已知客户名与金额，再跑 `gate.py`（A5 对外版内部信息泄露 / A13 来源标注）。
- **失效场景 3（规则计数漂移）**：`references/rules.md` 历史正文内“54 条/37 条/138 条”等为当时快照措辞，现行编号以正文最末 R 编号（R177）为准；自审：引用规则一律写 R 编号而非总数。
- **失效场景 4（外部门禁未装）**：同事机器无 `report-content-coherence`/`report-verify` 时 L2/L3 显式 SKIP——不能把 SKIP 读成「通过」，只能读作「未检查」。
- **失效场景 5（缺 PyYAML）**：`references/configs/*.yaml` 读不出来 → A30 显式 FAIL（`配置未加载`）并提示装 PyYAML，不再静默 PASS；自审：先 `pip install pyyaml` 再跑自检。
