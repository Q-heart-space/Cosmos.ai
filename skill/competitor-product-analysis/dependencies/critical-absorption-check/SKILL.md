---
space_scope: governance-core
reuse_depth: agnostic
scope_axis: governance
name: critical-absorption-check
contract: "@contract:skill scripts:critical_absorption_check.py outputs:知识库/intel/absorption_decisions.jsonl"
circuit: ④知识
description: "五层批判性吸收门禁（L1来源权威·L2事实可验证·L3第一性原理一致·L4跨空间验证·L5可证伪性）。机器分只作提示，吸收与否由人工五层字段裁决；缺人工五层即 awaiting_human_layers。"
layer: 项目·元治理
usage_class: 治理类
task_type: 吸收门禁
triggers:
  - 吸收检查
  - 批判性吸收
  - critical absorption
  - 五层吸收
  - 信息可信度
  - 这个信息能吸收吗
  - 外部权威源头
  - 外部权威验证
  - 查外部权威
  - 情报可信度
  - 外部信息验证
  - 值不值得吸收
  - 吸收审查
  - 采纳审查
  - 可信度审查
downstream:
  - qdr-meta-governance-review
  - cross-space-realtime-feedback
trust_level: confirm
version: 1.3.0-ext
agent_created: true
depends: []
suggests:
  - industry-report-studio
  - claim-evidence-validation
  - competitor-product-analysis
  - industry-research-analyst
deprecated: false
updated_at: 2026-11-16
---
🆕 v1.2.0（2026-11-16·**机器分降级为提示·人工五层＝唯一裁决源**·同源收口）：与 `scripts/critical_absorption_check.py` v1.8 对齐——**代码已改、技能文本未改**（原文仍写「按总分三级判吸收/暂存/拒绝」）⇒ 属**声明≠实现**，本轮据代码契约重写判定段。🛑 只改「谁说了算」：五层权重、关键词表、归一化、原有两条机器信号线（吸收线 80／观察线 60）**一律未动**，只降级为**提示语义**；五层评分定义**完整保留**（仍作人工打分参考）。
🛡️ v1.1.1（2026-11-04·同源问题整改）：①`depends` 由「脚本+宪法文档」清空为 `[]` —— 脚本已由 `contract` 声明，把材料当依赖会造成「任一缺失即死锁」（与 industry-report-studio §7.1 同一缺陷·当时只清了 13 个报告技能，本技能漏改）；②补 `suggests` 4 项（**只放真实引用方**·已逐项验证反向声明成立）—— 原 `suggests: None` ⇒ 被 4 个技能单向引用、无反向声明，违反「双向 suggests」原则；🛑 不把 `downstream` 那 2 项塞进 `suggests`：二者方向相反（downstream=我产出交给谁·suggests=我可能要用谁），混用会把「建议调用」误读成「建议被调用」；③正文「依赖」行更名为「脚本/依据」以免误读。
🛡️ v1.1.0 版本统一（2026-09-08·技能自进化·消除三处版本不一致）：frontmatter version 1.1 与正文版本行对齐·依赖脚本注明真实版本（critical_absorption_check.py v1.0·独立版本线）·残留 frontmatter 外 YAML 行清理。历史变更 v1.0→v1.1.0 未逐版留痕（见流程日记·不编造）。

> **版本**：v1.2.0 | **类型**：🛡️ 门禁技能 | **日期**：2026-07-19 | **状态**：活跃 | 🌳 M-107·宪法要求落地
> **触发词**：吸收检查、批判性吸收、critical absorption、五层吸收、信息可信度、这个信息能吸收吗、外部权威源头、外部权威验证、查外部权威、情报可信度、外部信息验证
> **脚本/依据**（🛑 不是技能依赖·已由 `contract` 声明脚本）：`scripts/critical_absorption_check.py` v1.8（机器分=提示·人工五层=唯一裁决源）、治理原则 §六·吸收门禁标准、跨空间模型 延伸 I.3
> **被依赖**：所有 Harvest-External 入口·file-intake 技能·research 报告撰写

# critical-absorption-check — 五层批判性吸收门禁

当 Q博士 从外部获取信息（研究/情报/AI建议/竞品数据）时，**必须**按本门禁完成五层判断——不是"看起来有用就吸收"，每一层都是独立判断。

🛑 **一句话口径**：**机器分只作提示，吸收与否由人工五层字段裁决**；缺人工五层 ⇒ `awaiting_human_layers`（**既不默认吸收、也不默认拒收**）。

## 五层批判性吸收（L1-L5）

> 下表**权重与满分条件仍是人工打分的判据**（机器按同一权重做只读打分，结果只作提示）。

| 层 | 权重 | 问题 | 满分条件 |
|:--|:--|:--|:--|
| L1·来源权威性 | 20% | 信息来自官网/论文/认证机构？ | 权威源（官网/GB标准/SCI论文） |
| L2·事实可验证 | 25% | 可复现的数据/代码/公开记录？ | ≥2 独立源可交叉验证 |
| L3·第一性原理一致性 | 25% | 与 Q博士 元原理一致？ | 不与第一定律/三重身份冲突 |
| L4·跨空间验证 | 15% | ≥2 独立空间或信源确认？ | ≥2 个业务空间均可复现 |
| L5·可证伪性 | 15% | 提出了可被验证为假的具体命题？ | 明确可证伪命题 |

## 执行流程

### Step 1：触发判定

以下场景自动触发：
- 用户说"查一下""研究一下""帮我看看"
- 文件摄入（file-intake）后需吸收
- AI 建议引用外部信息源
- 竞品分析发现新情报

### Step 2：机器打分（advisory·只作提示）

```bash
# 只出机器分（提示级·不构成裁决）
python scripts/critical_absorption_check.py --input "信息描述" --source "来源URL/文件"
# 文件输入同理
python scripts/critical_absorption_check.py --file analysis/some_report.md
# 要出裁决结论，必须带上人工五层字段
python scripts/critical_absorption_check.py --input "信息描述" --source "来源" --human-layers '{"verdict":"吸收","L1":18,"L2":22,"L3":21,"L4":13,"L5":14}'
```

脚本输出含：`scores`（L1-L5 分层分）、`machine_score`／`machine_verdict`（**保留·非裁决**）、`advisory_only=true`／`blocking=false`／`decision_authority=human_five_layer`、`absorption_status`／`status_basis`、`machine_signal`（人话说明）。

### Step 3：判定（🆕 口径：**人工五层裁决**）

| 人工五层字段 `verdict` / `decision` | `absorption_status` | 处置 | 记录位置 |
|:--|:--|:--|:--|
| 吸收 / absorb / absorbed | `absorbed` | ✅ 吸收——写入宪法/知识库/ | `trust_log.jsonl` |
| 暂存 / hold / holding / 待定 | `holding` | ⚠️ 暂存——标记待验证 | `知识库/intel/pending/` |
| 拒绝 / reject / rejected | `rejected` | ❌ 拒绝——记录原因 | `知识库/intel/rejected_absorption.jsonl` |
| **缺字段**／有层分但无裁决值／裁决值不在词表 | `awaiting_human_layers` | ⏸ **未判定**——既不默认吸收、也不默认拒收 | 待人工补五层后再判 |

🛑 **分数会随用词变化，不得据此判吸收**：2026-11-16 一手实验——同一份材料**一字证据不加**、只在末尾追加一行锚定词（第一性原理／独立信源／可证伪…），机器分即由 43 升至 73（L4/L5 各 0→15）；同批材料人工五层判 3 条该吸收（86.5／84.8／83.2），机器只给 43／79／71。⇒ 机器分**度量的是用词、不是证据**：既误杀真材料，也能被堆词绕过。

- `machine_score` / `machine_verdict` **仅作参考与留痕**：历史分数保留可查，但**不构成任何吸收/拒收依据**；
- 机器分的高或低**都不改变** `absorption_status` 的取值来源（唯一来源＝人工五层字段）；
- 退出码语义：`0`＝评估完成（advisory）｜`1`＝输入非法或内部错误｜`3`＝未判定（🛑 不再把「低于某条机器线」当进程拒绝依据）。

#### Step 3.1 人工五层**结构化**契约（🆕 2026-12-02·与代码 v1.9 同源）

`--human-layers '<json>'` 支持**结构化层分**，与脚本 `_normalize_human_layers()` 同口径：

```json
{"verdict": "吸收|暂存|拒绝",
 "layers": {"L1": 18, "L2": 23, "L3": 24, "L4": 12, "L5": 9},
 "reviewer": "人类标识", "evidence_refs": ["来源URL 或 文件:行"]}
```

- 权重上限：**L1≤20 / L2≤25 / L3≤25 / L4≤15 / L5≤15**；缺键或越界 ⇒ `awaiting_human_layers`（**具名原因；不猜、不默认吸收/拒收**）
- 输出恒带 `human_five_layer{layers, human_score, verdict, reviewer, evidence_refs, structured}`
- 只给 `verdict` 不给层分 ⇒ 仍可裁决，但 `structured=false`（**口径 A：存量不回溯**，历史期按未结构化披露）
- 🛑 机器分（`machine_score`/`machine_verdict`）**不参与裁决**；方向相反时如实并列并计同族次数


### Step 4：吸收后

吸收通过的信息进入 反馈闭环 管道（本体论 §9）：
- Mirror → 保存原始信息
- Audit → 通过后触发提案器检查是否需要宪法修正
- Recall → 写入知识库
- Loop → 自指涉验证

## 宪法依据

- 治理原则 §六·吸收门禁标准：8项技术审计 + 五层评分
- 治理原则 P1-12：任何空间输入须经五层判断方可吸收
- 跨空间模型 延伸 I.3：五层批判性吸收机制

## 盲区与自审
- 本技能的已知盲区：L3「第一性原理一致性」依赖 Q博士 元原理/第一定律的文本定义，若宪法术语本身模糊则该层评分偏主观；L4「跨空间验证」要求 ≥2 独立空间复现，若信息只涉及单一业务空间则该层天然无法满分；**机器分是关键词启发式**——同义表述不命中即记 0 分、`NEGATIVE_KEYWORDS` 仍字面匹配，故它只能当提示，无法替代对复杂情报（如竞品战略意图、未经验证的行业传闻）的人工判断；门禁只判"能否吸收"，不负责吸收后的落地校验。
- 自审方式：**机器分与人工直觉相反时，以人工五层为准**（并记录机器分留痕）；人工打分在某一层处于模糊区间或某层得 0 分时，先检查该层前提是否不适用（而非信息真有问题）；对得分偏高但仍可疑的信息，回到 L2 交叉验证，确认是否多源一致而非单源自洽。
- 🛑 复核提示：若见到「按总分三级阈值直接判吸收/暂存/拒绝」的旧表述（v1.1.1 及更早的判定段），**该口径已作废**——代码 v1.8 起机器分不再是裁决依据，一律回到本文件 Step 3。
