---
name: cross-space-realtime-feedback
expert_form: expert
expert_role: 跨空间实时反哺专家
description: Q博士 跨空间实时反哺技能——**以「竞品分析」为核心角度**，向外实时监测 GitHub 趋势 Agent 项目 / Karpathy 仓库 / arXiv / WorkBuddy·Kimi·Claude·Codex 产品发布等外部公共空间，向内对 Q博士 自身对话 JSONL / analysis/*.md 做自反哺（AI 输出空间），经 8 项安全审计门禁蒸馏为"可借鉴思路"反哺十三回路·知识回路。触发词：竞品分析、竞品抓取、实时反哺、竞品监测、外部情报、看看外面有什么新的、竞品动态、站在巨人肩上、内部反哺、自反哺评估。 能力边界：外部监测依赖 GitHub/arXiv 源可访问性，源变更/反爬则失效；8 项安全审计为固定清单，新型风险漏检。
version: 1.4.0-ext
agent_created: true
depends: []
suggests:
  - scripts/external_intelligence_scanner.py
  - scripts/external_intel_to_meta.py
  - your project rules file
  - governance/Q博士资产命名与落位规范.md
  - industry-intelligence-sourcebook
  - competitor-product-analysis
  - harvest-push
  - qdr-external-publish
  - file-intake
circuit: ⑧自反身性
type: 元治理基础设施
contract: "@contract:skill scripts:external_intelligence_scanner.py,external_intel_to_meta.py outputs:知识库/external_intel"
usage_class: 治理类
triggers:
  - 实时反哺
  - 外部情报
  - 看看外面有什么新的
  - 站在巨人肩上
  - 内部反哺
  - 自反哺评估
  - 竞品情报监测
  - GitHub趋势
  - 开源生态
  - Agent发布
  - AI竞品
  - 竞品抓取
  - arXiv
  - 竞品监测
  - qdr-meta-governance-review
  - industry-intelligence-sourcebook
  - competitor-product-analysis
space_scope: universal
reuse_depth: agnostic
scope_axis: governance
trust_level: auto
deprecated: false
updated_at: 2026-09-16
---

## 一、为什么需要这个技能

- Q博士 的原点需求是**跨空间复用**（任何项目 / 存储 / 个体 / 智能体 / GitHub 都是空间）。
- 外部公共空间（GitHub 41+ Agent 项目、Karpathy 体系、学术、竞品发布）是最廉价的"巨人肩膀"——**其中「竞品分析」（WorkBuddy / Kimi / Claude / Codex / 开源 Agent 框架）是最高频、最贴近 Q博士 进化的角度**。
- 但手工追踪不可持续、易遗漏、易违规引入代码。本技能将"外部 Harvest"工程化、定时化、审计化。
- **补充（v1.2）**：跨空间本体论 §15「AI 输出是空间的一种」+ 系统架构 反馈闭环 闭环已定为宪法级——本技能同步支持**向内自反哺**（把 Q博士 自身对话 / 分析当空间 Harvest），与向外 Harvest 互补。

---

## 二、触发条件

| 触发方式 | 示例 |
|:--|:--|
| 定时（推荐） | 每周日 12:30 自动化（接在周日维护后） |
| 用户显式·向外 | "抓一下这周竞品动态" / "实时反哺" / "看看外面有什么新的" / "竞品分析一下 XX" |
| 用户显式·自反哺（v1.2 新增） | "用跨空间实时反哺审自己的对话" / "内部反哺评估" |
| 事件驱动 | 重大竞品发布（如 Kimi / WorkBuddy 新版）后手动触发 |

---

## 三、监测源（Harvest-External 目标空间）

| 源空间 | 具体目标 | 关注维度 |
|:--|:--|:--|
| GitHub 趋势 | 搜索 topic: `ai-agent` / `multi-agent` / `agent-framework` / `llm-governance` / `agent-memory` / `observability`；按 stars 排序取 Top 变动 | 全部 |
| Karpathy 仓库 | `Karpathy/autoresearch` `llm-council` `nanochat` `rendergit` `reader3` 的 commit/release | 治理闭环 / 议会 / 本地内核 |
| arXiv | `cs.AI` `cs.MA`(多智能体) `cs.SE` 新提交，关键词 agent governance / memory / self-improvement | 学术母题 |
| 产品发布 | WorkBuddy / Kimi / Claude Code / Codex / OpenAI 官方博客与 changelog | 执行层能力边界 |
| 企业 AI OS | 金蝶灵基 / 北电数智 / 酷开 等发布动态 | 平台层互补 |
| **AI 输出 / 内部分析文档（v1.2 新增·向内）** | `~/__HOST_ROOT__/projects/<项目>/*.jsonl`（对话逐轮记录）、`analysis/*.md`、复盘纪要 | 治理 / 记忆 / 多智能体（自反哺） |

> 优先复用 `research/竞争/对标/Q博士_竞品与重点研究对象画像集_2026-07-07.md` 的"关系矩阵"作为监测白名单 / 黑名单。

---

## 四、六步反哺流水线（与跨空间本体论 §6.1 一致）

```
① Detect   发现外部空间变动（新仓库/高星增长/新论文/新发布）——或（自反哺）发现 Q博士 自身产出待审
② Extract  抓取相关条目原文（标题/摘要/stars/核心机制）——或（自反哺）读取对话 JSONL / 分析文档
③ Distill  蒸馏为"可借鉴思路"——剥离代码、剥离原始数据，只留架构模式/原则
④ Audit    过 8 项安全审计门禁（见第六节）——任一不过则丢弃或降级为人类裁决
⑤ Absorb  写入 知识库/external_intel/YYYYMMDD.json，并标记喂入十三回路·知识回路
⑥ Feedback(Distribute-External) 将有价值的 Q博士 方法论开源/写入白皮书，反哺生态
```

---

## 五、过滤维度（只收与 Q博士 相关的）

每条候选按以下维度打分，仅保留 ≥ 1 个高相关维度者：

| 维度 | 含义 | Q博士 对应 |
|:--|:--|:--|
| 治理 (governance) | 规则 / 审计 / 信任 / 复盘 | §14 / 3.3 / 3.6 / 3.9 |
| 记忆 (memory) | 记忆维护 / 遗忘 / 检索 | 3.1 / 3.7 |
| 多智能体 (multi-agent) | 调度 / 议会 / 集群 | 架构借鉴映射 §二 |
| 可观测 (observability) | trace / 评估 / 质量 | 3.9 / 3.13 |
| 本地可控 (local-first) | 本地 / 可迁移 / 轻依赖 | P0-1 / P0-4 |
| 文本治理 (text-governance) | Markdown / 提示即代码 | 铁律 / MEMORY |

---

## 六、8 项安全审计门禁（铁律·不可跳过）

任何外部输入在 Absorb 前必须全部通过；任一不过 → 丢弃或提交人类裁决（P0-3）。

| # | 门禁 | 检查内容 | 不过后果 |
|:--|:--|:--|:--|
| 1 | License | 仓库 License 是否允许思路参考（所有 OSI 开源均可，但须标注来源） | 丢弃 |
| 2 | Network | 是否要求联网调用外部 API / 服务才能运行 | 仅记录思路，不引其运行依赖 |
| 3 | Secrets | 是否含密钥 / 凭证 / token | 剔除，绝不写入 Q博士 |
| 4 | Dependencies | 是否引入非标准库 / 第三方依赖 | 只借思路，依赖违反 P0-2 则拒 |
| 5 | Data Format | 是否要求特定私有数据格式 / 云存储 | 只借模式，格式本地化重写 |
| 6 | Vendor Lock | 是否绑定特定平台 / 厂商 | 绑定则仅作"反面参照"，不借鉴实现 |
| 7 | Code Audit | 若必须引代码段，是否经人工审查无后门 | 未审不引 |
| 8 | Migration | 引入后是否破坏 Q博士 可迁移性 | 破坏则拒 |

> **红线**：绝不 `git clone` 后直接复制代码到 `scripts/`；绝不 `pip install` 竞品包；只把"思路"转为本地 Markdown / JSON + 标准 Python 重写。

### 6.1 向内适配段（v1.2 新增）

当 Harvest 目标为 **Q博士 自身产出（AI 输出空间）** 时，门禁 2 / 4 / 5 / 6 / 8 多 N/A（无外部依赖 / 无厂商锁定），但须额外声明：
- **不将内部草稿当外部事实**：自反哺结论仅用于 Q博士 自身优化，不向外误述。
- **不引入未审内部代码**：若从对话中提取到待复用的脚本片段，仍须过门禁 7（人工审查）方可落盘。
- **前置闸·规则（AN类）（状态断言前置审查·含肯定态）**：准备下"无价值/无新意/无违规"等**否定结论**前须过取证三问；准备说"还待办/状态是Y"等**肯定态结论**前须翻源复核（不凭摘要/上轮措辞）——与全局规则（AN类）（状态断言前置审查）对齐。

---

## 七、输出格式

### 7.1 结构化情报（机器可读）
`知识库/external_intel/YYYYMMDD.json`：
```json
{
  "date": "2026-07-07",
  "source": "GitHub/trending",
  "subject": "repo-name",
  "layer": "治理层|记忆层|执行层|平台层|学术",
  "distilled_idea": "一句话可借鉴思路",
  "maps_to": "Q博士 3.x / §14 / 架构借鉴映射 §二",
  "audit_passed": [1,2,3,4,5,6,7,8],
  "action": "absorb|defer|reject",
  "feedback_note": "可选：反哺生态的要点"
}
```

### 7.2 人类可读摘要（供周报 / 复盘消费）
`analysis/竞品实时反哺_YYYYMMDD.md`（遵循《资产命名与落位规范》📊=analysis 落位）：
- 本期新发现（按维度分组，**竞品分析维度单列优先**）
- 已吸收并落位（→ 哪个 Q博士 模块 / 相位）
- 已拒绝及原因（过哪道门禁失败）
- 对十三回路·知识回路的增量

### 7.3 自反哺评估模板（v1.2 新增）
`analysis/Q博士_内部反哺评估_YYYYMMDD.md`（今日实例已用此命名，固化为标准）：
- Detect / Extract：列出待审的自身产出（对话 JSONL / 分析文档）
- Distill：提炼出的升级信号 / 待办缺口
- Audit：8 门禁 + 规则（AN类）（状态断言前置审查）前置闸适用性
- Absorb：分批次（已闭合 / 待确认 / 待建）的吸收建议
- 与 §八 反馈闭环 闭环的衔接说明

---

## 八、与 Q博士 体系的集成

- **十三回路·知识回路**：Absorb 步骤直接喂入，成为外部供能源（跨空间本体论 §6.2）。
- **三通道·Harvest-External**：本技能即该通道的执行器（跨空间本体论 §六）。
- **竞品画像集**：作为监测白 / 黑名单与"可借 / 不可借"标注源——**竞品分析为本技能首要角度**。
- **战略宪章 P1-12（批判性吸收·五层判断）**：所有外部权威 / 竞品 / AI 输出输入经本技能 Harvest 后，须过五层判断（权威层级 / 相关性 / 可验证 / 可逆性 / 主权安全）方可 Absorb（S-11 ② 闭环）。
- **架构借鉴映射**：吸收后的落位规则（借什么、禁什么、落哪个相位）依据该文档。
- **实时反哺专家形态**：本技能可同时以"专家"身份在 expert 中心注册，提供"竞品情报咨询"。
- **反馈闭环 闭环（v1.2 新增）**：自反哺产物经 `Mirror（镜像自身产出）→ Audit（审计）→ Distill（蒸馏）→ Recall（召回）→ Feedback（反馈进化）` 闭环（系统架构 §2.7）；与 **战略宪章 P1-13（提问即升级）** 联动——对话后知识沉淀自动路由回本技能，形成"外部 Harvest + 内部自反哺"双轨。详见跨空间本体论 §15。

---

## 九、约束与边界（P0 优先）

- 本技能**只做 Harvest-External / 自反哺 与 Distill**，不替业务智能体执行任务（P0-3 人类最终决策）。
- 所有网络抓取须遵守来源站 robots / 条款；不抓取付费墙内容。
- 成本：仅用轻量模型 / 本地脚本做过滤与蒸馏，重推理交给指定模型（P0-2）。
- 频率上限：定时每周一次，避免请求风暴与成本失控（P0-5 渐进自治）。

---

## 十、- 修改本技能后，须同步检查：`your project task router`（新增"竞品抓取 / 竞品分析"路由）、`知识库/external_intel/` 写入契约、`analysis/竞品实时反哺_*.md` 与 `analysis/Q博士_内部反哺评估_*.md` 头格式。
- 版本号变更须在本文件 frontmatter 与 FILE MANIFEST 同步。
- **落位与命名**：本技能所有产出（外部情报 JSON / 人类可读摘要 / 自反哺评估 / 画像集引用）须遵循 `governance/Q博士资产命名与落位规范.md` v1.0——分析类产出归 `analysis/`、文档头部须带类型标记；写前须经 `scripts/preflight_check.py --check naming` 校验（命名即命运·M1）。
- **改名同步（v1.2）**：本技能由 `competitor-realtime-feedback` 更名为 `cross-space-realtime-feedback`（2026-07-09），涉及 `your project task router/route.py`、`skill_routes.json`、`技能注册表同步器`、`FILE MANIFEST`、`asset_registry.json`、各宪法文档共 15+ 处引用，均已一次性同步（规则（B类） 全量依赖扫描）。

---

## 十一、GitHub 情报缓存回写（fill cache·🆕 2026-08-21）

> **背景**：`external_intelligence_scanner`（七源扫描器）v2.5 起对 GitHub 源不做网络抓取（走 GitHub MCP 认证通道），`--scan` 对 GitHub 显示 pending 直到 AI 会话实时填充。此前缺回写入口，AI 会话拿到的 GitHub 情报无法落盘。

**AI 会话拿到 GitHub 情报后回写缓存**（让 `--scan` 离线可读）：

```bash
python scripts/external_intelligence_scanner.py --fill GitHub --content-file <payload.json>
```

payload.json 结构：
```json
{
  "findings": [{"category": "governance", "text": "情报正文", "reference": "来源URL", "relevance": 80}],
  "summary": "一句话摘要",
  "recommendations": [{"action": "absorb", "detail": "建议"}],
  "priority": "P2"
}
```

- 验证：`--source GitHub --json` 应显示 `status=filled`（不再 pending）
- 缓存目录默认 `__HOST_ROOT__/external_intelligence_cache/`·`--cache-dir` 可覆盖
- 同类源（Karpathy/GitHub Topics）同样适用

---

## 十二、周度执行强制项·伪新鲜防护（🆕 2026-09-06 教训落地·v1.3）

> **背景（规则（AN类） 翻源复核触发）**：2026-09-06 周度执行发现——当日早前简报为 08-26/08-30 **旧缓存重渲染**（7 源 0 新鲜·`scanned_at` 陈旧），内容看似"今日简报"实为上周数据 = **伪新鲜**。不翻源复核会以缓存冒充本周情报。

**强制项（周度自动化与手动执行均适用）**：
1. **缓存时点闸**：生成简报前逐源检查缓存 `scanned_at`/回填时点——**任一源数据时点 >7 天 → 禁止直接以缓存生成简报**；须 WebSearch/API 实时抓取该源增量后 `--fill` 回填，方可进入 `--scan --report`。
2. **时效声明段**：简报保留「缓存时效声明」表（源/数据时点/新鲜/陈旧），陈旧源显式标注"下期补抓"——宁可明示陈旧，不可伪装新鲜。
3. **锚点自检**：重生成后 grep 本周情报锚点（新论文 ID/新发布版本号）确认写入，非仅行数增长。
4. **回填四源惯例**（GitHub/Karpathy/arXiv/ProductWatch 为最高频源）：回填后 `--source <S> --json` 应显示 `status=filled` 且 findings>0。

**关联流程**：本期完成后在自动化记忆登记数据时点（新鲜/陈旧源清单）→ 下期执行先读该清单补抓陈旧源。

---

## 十三、登记后必须验证落库（🆕 2026-09-14 教训落地·v1.4）

> **背景**：2026-09-14 周度执行在「⑤Absorb 之后登记任务」环节发现——`task_factory --create --apply --execute` **打印 `✅` 但写入零落地**（连跑两次同一 ID `T-3-1486`，plan mtime 未动、grep=0）。根因=CLI 忽略 `insert_task_to_plan` 返回值（假回执）+ 网关 token 时区相减异常致 fail-closed 阻断。**以工具回执为准 = 假完成**。

**强制项（登记任务/规则后均适用）**：
1. **双边验证**：登记后必须**两证据同时成立**才可声明落地——① 目标文件 `mtime` 变化 ② 按唯一键（任务 ID / 规则名）`grep` 命中。**仅有 CLI `✅` 不构成证据**。
2. **ID 唯一性副证**：连续登记多条时，若打印出**相同 ID** → plan 未变（ID 由 plan 现状推导）→ 立即判定写入失败。
3. **失败即报不静默**：写入未落地须在报告中写「未落地 + 阻塞点」，**禁止**以「已登记」收尾；登记受阻的任务单独列「待人工登记」并附阻塞理由。
4. **不得绕过门禁**：被门禁阻断时（如查存量硬检查）**不得以改写措辞规避或强闯**；如实报告阻塞点，交人裁决。
5. **同批发现即报**：执行中暴露的**跨领域阻断级缺陷**（即使超出反哺范围）按「发现问题即给方案 + 递归闭环」原则当场修复并真跑验证，同时登记任务。

**关联流程**：本期完成后把「未落地/待人工登记/未获取源」三项写入自动化记忆的遗留段。

---

*本技能遵循跨空间本体论与战略宪章。仅借鉴思想，不引入任何第三方代码。竞品分析为本技能核心角度，自反哺（AI 输出空间）为 v1.2 扩展能力。*

## 盲区与自审（反模式#45）

- 盲区声明：外部监测依赖 GitHub/arXiv 等源可访问性，源变更/反爬则失效；8 项安全审计是固定清单，新型风险漏检
- 自审：cross-space-realtime-feedback 的方法边界若在实战中失效，登记反模式门禁映射表 + 更新本段落